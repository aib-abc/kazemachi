"""Exercise the same TCP transport as the APK, bound solely to the local loopback device."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
JDK = os.environ.get("KAZEMI_JDK") or os.environ.get("JAVA_HOME")
SDK = os.environ.get("KAZEMI_SDK") or os.environ.get("ANDROID_HOME") or "E:/dsh-android/sdk"
ANDROID = Path(SDK) / "platforms/android-34/android.jar"
SOURCE = ROOT / "android/src/town/kazemi/explore/RoomLink.java"


def jdk(tool):
    if JDK:
        return str(Path(JDK) / "bin" / tool)
    return shutil.which(tool) or str(Path("E:/dsh-android/jdk/jdk-17.0.20.1+1/bin") / tool)


HARNESS = r'''
package town.kazemi.explore;

import java.net.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;

public class RoomLinkTest {
    static RoomSession.Lan loop;
    static void check(boolean ok) { if (!ok) throw new AssertionError(); }

    static final class Actor implements AutoCloseable {
        final BlockingQueue<Map<String,String>> events = new LinkedBlockingQueue<>();
        final RoomSession session = new RoomSession((room, detail) -> events.offer(detail));

        Map<String,String> next(String type, long millis) throws Exception {
            Map<String,String> event = events.poll(millis,TimeUnit.MILLISECONDS);
            if (event == null || !type.equals(event.get("type")))
                throw new AssertionError("expected " + type + " got " + event);
            return event;
        }
        Map<String,String> next(String type) throws Exception { return next(type,5000); }
        String host() throws Exception {
            session.runAsync(true, () -> session.listen(loop));
            Map<String,String> msg = next("hosting");
            check(msg.get("ip").equals("127.0.0.1") && msg.get("code").matches("[0-9]{6}"));
            return msg.get("code");
        }
        void join(String code) {
            session.runAsync(false, () -> session.connect(loop, loop.address, code));
        }
        public void close() { session.stop(); }
    }

    static String incorrect(String code) {
        return (code.startsWith("0") ? "1" : "0") + code.substring(1);
    }

    static void validateAddresses() throws Exception {
        for(String s : new String[]{null, "", "localhost", "10.0.0.0:80", "0x0a000001",
                "10.0.1", "192.168.0.256", "10.0..2", "172.32.0.1", "1.1.1.1", "169.254.1.2",
                "127.0.0.1", "::1", "::ffff:10.0.0.1", "203.0.113.2", "10.001.1.1"})
            check(RoomSession.parse(s) == null);
        for(String s : new String[]{"192.168.0.1","10.123.4.6","172.16.0.1","172.31.255.253"})
            check(RoomSession.parse(s).getHostAddress().equals(s));
        RoomSession.Lan wifi = new RoomSession.Lan(RoomSession.parse("192.168.4.2"),24);
        check(wifi.contains(RoomSession.parse("192.168.4.111")));
        check(!wifi.contains(RoomSession.parse("192.168.4.255")));
        check(!wifi.contains(RoomSession.parse("192.168.4.0")));
        check(!wifi.contains(RoomSession.parse("192.168.5.111")));
        try(Actor bad = new Actor()){
            bad.session.start(false,"10.0.0.1","12345");
            check(bad.next("closed").get("reason").contains("六位"));
        }
        System.out.println("OK IPv4, subnet and room-code validation");
    }

    static void pair(boolean full) throws Exception {
        try(Actor host = new Actor(); Actor client = new Actor()) {
            String code = host.host();
            check(!host.session.send("{}"));
            try(Actor bad = new Actor()) {
                bad.join(incorrect(code));
                check(bad.next("closed").get("reason").contains("不正确"));
            }
            client.join(code);
            check(host.next("connected").get("role").equals("host"));
            check(client.next("connected").get("role").equals("client"));
            check(!client.session.send("invalid") && !client.session.send(null));
            String max = "{\"a\":\"" + new String(new char[RoomSession.MAX_BYTES-8]).replace('\0','a') + "\"}";
            check(max.length() == RoomSession.MAX_BYTES && !client.session.send(max.replace('a','水')));
            check(client.session.send(max));
            check(max.equals(host.next("message").get("data")));
            if (full) Thread.sleep(RoomSession.IDLE_MS + 500L);
            for(int i=0; i<32; ++i) {
                check(client.session.send("{\"x\":" + i + "}"));
                check(host.session.send("{\"spell\":\"海啸\",\"i\":" + i + "}"));
            }
            for(int i=0; i<32; ++i) {
                check(host.next("message").get("data").equals("{\"x\":" + i + "}"));
                check(client.next("message").get("data").equals("{\"spell\":\"海啸\",\"i\":" + i + "}"));
            }
            if (full) {
                host.session.stop();
                client.next("closed");
            } else {
                client.session.stop();
                host.next("closed");
            }
            check(!host.session.send("{}") && !client.session.send("{}"));
            check(host.events.isEmpty() && client.events.isEmpty());
        }
        System.out.println("OK pairing, UTF-8, byte limits, ordered exchange and disconnection"
                + (full ? " (including heartbeat)" : ""));
    }

    static void corruptOrSilent(int mode) throws Exception {
        try(Actor host = new Actor()) {
            String code = host.host();
            try(Socket raw = new Socket(loop.address, RoomSession.PORT)) {
                raw.setSoTimeout(4500);
                DataInputStream in = new DataInputStream(raw.getInputStream());
                DataOutputStream out = new DataOutputStream(raw.getOutputStream());
                check(in.readInt() == RoomSession.MAGIC);
                out.write(code.getBytes(StandardCharsets.US_ASCII));
                check(in.readUnsignedByte() == 1);
                host.next("connected");
                if (mode == 1) out.writeShort(RoomSession.MAX_BYTES+1);
                if (mode == 2) {
                    out.writeShort(3); out.write(new byte[]{'{', (byte)0xff, '}'});
                }
                Map<String,String> event = host.next("closed",RoomSession.IDLE_MS+4000L);
                if (mode == 0) check(event.get("reason").contains("超时"));
            }
        }
        System.out.println("OK " + new String[]{"silent peer timeout","oversized frame","invalid UTF-8"}[mode]);
    }

    static void limitAttempts() throws Exception {
        try(Actor host = new Actor()) {
            String bad = incorrect(host.host());
            for(int i=0;i<5;++i) {
                try (Actor player = new Actor()) {
                    player.join(bad);
                    check(player.next("closed").get("reason").contains("不正确"));
                }
            }
            check(host.next("closed").get("reason").contains("五次"));
        }
        System.out.println("OK five invalid pairings retire a code");
    }

    public static void main(String[] args) throws Exception {
        loop = new RoomSession.Lan(InetAddress.getByName("127.0.0.1"),8);
        validateAddresses();
        pair(false);
        limitAttempts();
        corruptOrSilent(1);
        corruptOrSilent(2);
        corruptOrSilent(0);
        pair(true);
        try(Actor waiting = new Actor()) { waiting.host(); }
        try(Actor reopened = new Actor()) { reopened.host(); }
        System.out.println("OK cancelled room releases listener");
    }
}
'''


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="kazemachi-lan-") as temp:
        harness = Path(temp) / "RoomLinkTest.java"
        harness.write_text(HARNESS, encoding="utf-8")
        subprocess.run([jdk("javac"), "--release", "8", "-encoding", "UTF-8", "-classpath",
                        ANDROID, "-d", temp, SOURCE, harness], check=True, timeout=45)
        subprocess.run([jdk("java"), "-cp", temp, "town.kazemi.explore.RoomLinkTest"],
                       check=True, timeout=80)
