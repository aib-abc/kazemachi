package town.kazemi.explore;

import android.webkit.JavascriptInterface;
import android.webkit.WebView;

import java.io.BufferedOutputStream;
import java.io.Closeable;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.net.BindException;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.InterfaceAddress;
import java.net.NetworkInterface;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.SocketTimeoutException;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Arrays;
import java.util.Enumeration;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

import org.json.JSONObject;

/** Only installed in the APK's packaged, network-blocked WebView. */
public final class RoomLink {
    private final WebView view;
    private volatile RoomSession current;
    private boolean destroyed;

    RoomLink(WebView view) { this.view = view; }

    @JavascriptInterface public void host() { open(true, "", ""); }
    @JavascriptInterface public void join(String ip, String code) { open(false, ip, code); }

    private synchronized void open(boolean host, String ip, String code) {
        if (destroyed) return;
        close();
        current = new RoomSession(this::dispatch);
        current.start(host, ip, code);
    }

    @JavascriptInterface public boolean send(String json) {
        RoomSession session = current;
        return session != null && session.send(json);
    }

    @JavascriptInterface public synchronized void close() {
        RoomSession old = current;
        current = null;
        if (old != null) old.stop();
    }

    synchronized void destroy() {
        destroyed = true;
        close();
    }

    private void dispatch(RoomSession sender, Map<String,String> details) {
        if (current != sender) return;
        // The packet is *always* a quoted string in detail.data, never executable source.
        String json = new JSONObject(details).toString()
                .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029");
        String script = "window.dispatchEvent(new CustomEvent('kaze:lan',{detail:" + json + "}))";
        if ("message".equals(details.get("type")) && sender.pending.incrementAndGet() > 256) {
            sender.end("对战消息积压，请重新联机");
            return;
        }
        view.post(() -> {
            // Discard stale callbacks after a room change or WebView replacement.
            if (current != sender) return;
            view.evaluateJavascript(script, ignored -> {
                if ("message".equals(details.get("type"))) sender.pending.decrementAndGet();
            });
        });
    }
}

/** One room per connection. No sockets, listeners or worker threads while offline. */
final class RoomSession {
    static final int PORT = 42817;
    static final int MAGIC = 0x4b5a4d32;  // KZM2
    static final int MAX_BYTES = 8192;
    static final int IDLE_MS = 12000;
    private static final int HANDSHAKE_MS = 3800;
    private static final int WAIT_MS = 300000;
    private final ArrayBlockingQueue<byte[]> queue = new ArrayBlockingQueue<>(64);
    final AtomicInteger pending = new AtomicInteger();
    private final Sink sink;
    private volatile boolean connected;
    private volatile boolean stopped;
    private volatile ServerSocket listener;
    private volatile Socket remote;
    private volatile Thread writer;

    interface Sink { void accept(RoomSession sender, Map<String,String> detail); }

    RoomSession(Sink sink) { this.sink = sink; }

    static final class Lan {
        final InetAddress address;
        private final int mask;

        Lan(InetAddress address, int prefix) {
            this.address = address;
            this.mask = -1 << (32 - prefix);
        }

        private static int bits(InetAddress ip) {
            return ByteBuffer.wrap(ip.getAddress()).getInt();
        }

        boolean contains(InetAddress peer) {
            if (!(peer instanceof Inet4Address)) return false;
            int x = bits(peer);
            if (((x ^ bits(address)) & mask) != 0) return false;
            // No network or broadcast addresses on conventional LAN subnets.
            return mask == -2 || ((x & ~mask) != 0 && (x & ~mask) != ~mask);
        }

        static Lan find(InetAddress peer) throws IOException {
            Enumeration<NetworkInterface> nets = NetworkInterface.getNetworkInterfaces();
            int highest = 0;
            Lan best = null;
            while (nets != null && nets.hasMoreElements()) {
                NetworkInterface net = nets.nextElement();
                String name = net.getName().toLowerCase(Locale.ROOT);
                // Avoid mobile data and VPN interfaces with private IPv4 addresses.
                int score = name.startsWith("wlan") || name.startsWith("wifi") ? 3
                        : name.startsWith("ap") || name.startsWith("swlan")
                          || name.startsWith("softap") || name.startsWith("br") ? 2
                        : name.startsWith("eth") || name.startsWith("rndis") ? 1 : 0;
                if (score <= highest || !net.isUp() || net.isLoopback() || net.isPointToPoint()) continue;
                for (InterfaceAddress info : net.getInterfaceAddresses()) {
                    InetAddress ip = info.getAddress();
                    int prefix = info.getNetworkPrefixLength();
                    if (!(ip instanceof Inet4Address) || !ip.isSiteLocalAddress()
                            || prefix < 1 || prefix > 31) continue;
                    Lan local = new Lan(ip, prefix);
                    if (peer == null || local.contains(peer)) {
                        highest = score;
                        best = local;
                        break;
                    }
                }
            }
            return best;
        }
    }

    // Only literal RFC 1918 IPv4 addresses. No DNS queries, URLs or selectable ports.
    static InetAddress parse(String input) throws IOException {
        if (input == null || input.length() > 32) return null;
        String[] parts = input.trim().split("\\.", -1);
        if (parts.length != 4) return null;
        byte[] raw = new byte[4];
        for (int i = 0; i < parts.length; i++) {
            if (!parts[i].matches("0|[1-9][0-9]{0,2}")) return null;
            int x = Integer.parseInt(parts[i]);
            if (x > 255) return null;
            raw[i] = (byte)x;
        }
        InetAddress ip = InetAddress.getByAddress(raw);
        return ip.isSiteLocalAddress() ? ip : null;
    }

    void start(boolean host, String input, String code) {
        runAsync(host, () -> {
            InetAddress peer = host ? null : parse(input);
            if (!host && (peer == null || code == null || !code.matches("[0-9]{6}"))) {
                end("请填写房主的局域网 IPv4 地址和六位房间码");
                return;
            }
            Lan local = Lan.find(peer);
            if (local == null) {
                end(host ? "未找到局域网 IPv4 地址，请连接 Wi-Fi 或开启热点"
                        : "请连接与房主相同的 Wi-Fi，并检查房主地址");
                return;
            }
            if (host) listen(local);
            else connect(local, peer, code);
        });
    }

    interface Task { void run() throws IOException; }

    void runAsync(boolean host, Task task) {
        new Thread(() -> {
            try {
                if (!stopped) task.run();
            } catch (SocketTimeoutException timeout) {
                end(connected ? "对方连接超时" : "连接超时，请检查房主地址和无线网络");
            } catch (BindException occupied) {
                end(host ? "房间端口被占用或网络已切换，请重试" : "本机网络地址已变更，请重试");
            } catch (SecurityException denied) {
                end("无法访问局域网，请检查系统的网络权限");
            } catch (IOException | RuntimeException error) {
                end(connected ? "对方已离开或连接中断" : host ? "创建房间失败，请重新连接 Wi-Fi"
                        : "无法加入，请确认房间仍在等待且 Wi-Fi 允许设备互访");
            } finally {
                stop();
            }
        }, "Kazemachi-LAN").start();
    }

    void listen(Lan local) throws IOException {
        String code = String.format(Locale.ROOT, "%06d", new SecureRandom().nextInt(1000000));
        try (ServerSocket server = new ServerSocket()) {
            listener = server;
            if (stopped) return;
            server.setReuseAddress(true);
            server.bind(new InetSocketAddress(local.address, PORT), 2);
            server.setSoTimeout(1000);
            event("hosting", "ip", local.address.getHostAddress(), "code", code);
            long until = System.nanoTime() + TimeUnit.MILLISECONDS.toNanos(WAIT_MS);
            int denied = 0;
            while (!stopped && System.nanoTime() < until) {
                Socket next;
                try { next = server.accept(); }
                catch (SocketTimeoutException tick) { continue; }
                try (Socket socket = next) {
                    remote = socket;
                    if (stopped) return;
                    if (!local.contains(socket.getInetAddress())) continue;
                    boolean accepted;
                    try {
                        socket.setSoTimeout(HANDSHAKE_MS);
                        DataOutputStream out = new DataOutputStream(socket.getOutputStream());
                        out.writeInt(MAGIC);
                        byte[] supplied = new byte[6];
                        new DataInputStream(socket.getInputStream()).readFully(supplied);
                        accepted = Arrays.equals(supplied, code.getBytes(StandardCharsets.US_ASCII));
                        out.writeByte(accepted ? 1 : 0);
                    } catch (IOException handshakeFailure) {
                        // A failed pairing attempt must not close the waiting room.
                        continue;
                    }
                    if (!accepted) {
                        if (++denied >= 5) {
                            end("房间码连续输错五次，请重新开房");
                            return;
                        }
                        continue;
                    }
                    disconnect(server);
                    exchange(socket, "host");
                    return;
                }
            }
            end("五分钟无人加入，请重新开房");
        }
    }

    void connect(Lan local, InetAddress peer, String code) throws IOException {
        try (Socket socket = new Socket()) {
            remote = socket;
            if (stopped) return;
            socket.bind(new InetSocketAddress(local.address, 0));
            socket.connect(new InetSocketAddress(peer, PORT), 5500);
            socket.setSoTimeout(HANDSHAKE_MS);
            DataInputStream in = new DataInputStream(socket.getInputStream());
            if (in.readInt() != MAGIC) {
                end("房间协议不匹配，请使用相同版本");
                return;
            }
            socket.getOutputStream().write(code.getBytes(StandardCharsets.US_ASCII));
            if (in.readUnsignedByte() != 1) {
                end("房间码不正确，请核对六位数字");
                return;
            }
            exchange(socket, "client");
        }
    }

    private void exchange(Socket socket, String role) throws IOException {
        if (stopped) return;
        socket.setSoTimeout(IDLE_MS);
        socket.setTcpNoDelay(true);
        DataInputStream in = new DataInputStream(socket.getInputStream());
        DataOutputStream out = new DataOutputStream(new BufferedOutputStream(socket.getOutputStream()));
        writer = new Thread(() -> writeLoop(out), "Kazemachi-Send");
        writer.start();
        connected = true;
        event("connected", "role", role);
        long reset = System.nanoTime();
        int count = 0;
        while (!stopped) {
            int size = in.readUnsignedShort();
            long now = System.nanoTime();
            if (now - reset >= 1000000000L) { count = 0; reset = now; }
            if (size > MAX_BYTES || ++count > 180) throw new IOException("Packet limit");
            if (size == 0) continue;
            byte[] payload = new byte[size];
            in.readFully(payload);
            String json = StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(payload)).toString();
            if (!envelope(json)) throw new IOException("Invalid envelope");
            event("message", "data", json);
        }
    }

    private void writeLoop(DataOutputStream out) {
        try {
            while (!stopped) {
                byte[] next = queue.poll(2, TimeUnit.SECONDS);
                // A zero-length frame keeps a peer alive while a map loads.
                out.writeShort(next == null ? 0 : next.length);
                if (next != null) out.write(next);
                out.flush();
            }
        } catch (InterruptedException cancelled) {
            Thread.currentThread().interrupt();
        } catch (IOException error) {
            end("对方已离开或连接中断");
        }
    }

    private static boolean envelope(String data) {
        return data != null && data.length() <= MAX_BYTES && data.startsWith("{") && data.endsWith("}");
    }

    boolean send(String data) {
        if (stopped || !connected || !envelope(data)) return false;
        byte[] raw = data.getBytes(StandardCharsets.UTF_8);
        if (raw.length > MAX_BYTES) return false;
        if (queue.offer(raw)) return true;
        end("网络拥堵，请重新联机");
        return false;
    }

    private void event(String type, String... fields) {
        if (stopped && !type.equals("closed")) return;
        Map<String,String> payload = new HashMap<>();
        payload.put("type", type);
        for (int i = 0; i < fields.length; i += 2) payload.put(fields[i], fields[i+1]);
        sink.accept(this, payload);
    }

    synchronized void end(String reason) {
        if (stopped) return;
        stop();
        event("closed", "reason", reason);
    }

    synchronized void stop() {
        if (stopped) return;
        stopped = true;
        if (writer != null) writer.interrupt();
        disconnect(listener);
        disconnect(remote);
        queue.clear();
    }

    private static void disconnect(Closeable socket) {
        if (socket != null) {
            try { socket.close(); } catch (IOException ignored) { }
        }
    }
}
