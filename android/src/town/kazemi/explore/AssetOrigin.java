package town.kazemi.explore;

import android.content.res.AssetFileDescriptor;
import android.content.res.AssetManager;
import android.net.Uri;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import java.io.ByteArrayInputStream;
import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/** A read-only HTTPS origin backed exclusively by the APK's assets/game directory. */
final class AssetOrigin {
    static final String HOST = "appassets.androidplatform.net";
    static final String START = "https://" + HOST + "/index.html";
    private final AssetManager assets;

    AssetOrigin(AssetManager assets) { this.assets = assets; }

    static boolean local(Uri uri) {
        return "https".equals(uri.getScheme()) && HOST.equals(uri.getEncodedAuthority());
    }

    static String file(Uri uri) {
        String path = uri.getPath();
        if (path == null || path.equals("/")) return "index.html";
        if (!path.startsWith("/") || path.contains("\\") || path.indexOf(0) >= 0) return null;
        path = path.substring(1);
        for (String part : path.split("/", -1))
            if (part.isEmpty() || part.equals(".") || part.equals("..")) return null;
        return path;
    }

    static String mime(String path) {
        switch (path.substring(path.lastIndexOf('.') + 1).toLowerCase(Locale.ROOT)) {
            case "html": return "text/html";
            case "mjs": case "js": return "application/javascript";
            case "css": return "text/css";
            case "json": case "map": return "application/json";
            case "txt": case "glsl": return "text/plain";
            case "glb": return "model/gltf-binary";
            case "gltf": return "model/gltf+json";
            case "wasm": return "application/wasm";
            case "png": return "image/png";
            case "jpg": case "jpeg": return "image/jpeg";
            case "avif": return "image/avif";
            case "webp": return "image/webp";
            case "ktx2": return "image/ktx2";
            case "gif": return "image/gif";
            case "ico": return "image/x-icon";
            case "svg": return "image/svg+xml";
            case "ttf": return "font/ttf";
            case "otf": return "font/otf";
            case "woff": return "font/woff";
            case "woff2": return "font/woff2";
            case "mp3": return "audio/mpeg";
            case "ogg": case "opus": return "audio/ogg";
            case "m4a": return "audio/mp4";
            case "wav": return "audio/wav";
            case "aac": return "audio/aac";
            case "mp4": return "video/mp4";
            case "webm": return "video/webm";
            default: return "application/octet-stream";
        }
    }

    private static WebResourceResponse error(int status, String text) {
        return new WebResourceResponse("text/plain", "UTF-8", status, text,
            new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
    }

    private static final class Slice extends FilterInputStream {
        private long remaining;
        private long toStart;
        Slice(InputStream in, long first, long last) {
            super(in);
            toStart = first;
            remaining = last + 1;
        }
        // Android WebView can call skip(first) on intercepted range requests
        // before it reads the body. Defer any unapplied offset to the first read.
        private void position() throws IOException {
            while (toStart > 0)
                if (skip(toStart) <= 0) throw new IOException("Invalid offset");
        }
        @Override public int read() throws IOException {
            position();
            if (remaining <= 0) return -1;
            int value = super.read();
            if (value >= 0) remaining--;
            return value;
        }
        @Override public int read(byte[] buffer, int off, int len) throws IOException {
            if (len == 0) return 0;
            position();
            if (remaining <= 0) return -1;
            int n = super.read(buffer, off, (int)Math.min(remaining, len));
            if (n > 0) remaining -= n;
            return n;
        }
        @Override public int available() throws IOException {
            return (int)Math.min(remaining, super.available());
        }
        @Override public long skip(long n) throws IOException {
            long skipped = super.skip(Math.min(n, remaining));
            if (skipped > 0) {
                remaining -= skipped;
                toStart = Math.max(0, toStart - skipped);
            }
            return skipped;
        }
    }

    WebResourceResponse serve(WebResourceRequest request) {
        Uri uri = request.getUrl();
        boolean head = request.getMethod().equals("HEAD");
        if (!local(uri) || (!head && !"GET".equals(request.getMethod()))) return error(403, "Forbidden");
        String path = file(uri);
        if (path == null) return error(400, "Bad Request");
        AssetFileDescriptor fd = null;
        try {
            fd = assets.openFd("game/" + path);
            long size = fd.getLength(), first = 0, last = size - 1;
            String range = null;
            for (Map.Entry<String, String> entry : request.getRequestHeaders().entrySet())
                if ("range".equalsIgnoreCase(entry.getKey())) range = entry.getValue();
            boolean partial = range != null && range.startsWith("bytes=") && !range.contains(",");
            if (partial) {
                String[] pair = range.substring(6).split("-", -1);
                if (pair.length != 2) return error(416, "Range Not Satisfiable");
                if (pair[0].isEmpty()) {
                    first = Math.max(0, size - Long.parseLong(pair[1]));
                } else {
                    first = Long.parseLong(pair[0]);
                    if (!pair[1].isEmpty()) last = Math.min(last, Long.parseLong(pair[1]));
                }
                if (first < 0 || first > last) return error(416, "Range Not Satisfiable");
            }
            long length = last - first + 1;
            String mime = mime(path);
            Map<String,String> headers = new HashMap<>();
            headers.put("Content-Length", Long.toString(length));
            headers.put("Cache-Control", "no-store");
            headers.put("Accept-Ranges", "bytes");
            headers.put("X-Content-Type-Options", "nosniff");
            if (partial) headers.put("Content-Range", "bytes " + first + "-" + last + "/" + size);
            if (mime.equals("text/html")) headers.put("Content-Security-Policy",
                "default-src 'self' data: blob:; script-src 'self' blob: 'unsafe-inline' 'wasm-unsafe-eval'; "
                + "style-src 'self' 'unsafe-inline'; connect-src 'self' data: blob:; "
                + "worker-src 'self' blob:; object-src 'none'; base-uri 'self'; form-action 'none'; frame-src 'none'");
            String encoding = (mime.startsWith("text/") || mime.equals("application/javascript")
                || mime.equals("application/json") || mime.equals("model/gltf+json")) ? "UTF-8" : null;
            InputStream stream = new ByteArrayInputStream(new byte[0]);
            if (!head) {
                stream = fd.createInputStream();
                if (partial) stream = new Slice(stream, first, last);
                fd = null; // The AssetFileDescriptor stream now owns this descriptor.
            }
            return new WebResourceResponse(mime, encoding, partial ? 206 : 200,
                partial ? "Partial Content" : "OK", headers, stream);
        } catch (NumberFormatException malformed) {
            return error(416, "Range Not Satisfiable");
        } catch (IOException missing) {
            return error(404, "Not Found");
        } finally {
            if (fd != null) try { fd.close(); } catch (IOException ignored) { }
        }
    }
}
