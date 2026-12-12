package org.jarvis.companion;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.nio.charset.StandardCharsets;

import org.json.JSONException;
import org.json.JSONObject;

final class BridgeClient {
    private volatile HttpURLConnection active;
    private volatile boolean closed;

    String send(String token, String message) throws IOException, JSONException {
        if (!BridgePolicy.isSessionToken(token) || !BridgePolicy.isMessage(message)) {
            throw new IllegalArgumentException("Invalid token or message.");
        }
        byte[] request = new JSONObject().put("message", message).toString().getBytes(StandardCharsets.UTF_8);
        if (request.length > BridgePolicy.MAX_REQUEST_BYTES) {
            throw new IOException("The message exceeds the PC bridge byte limit.");
        }
        HttpURLConnection connection = (HttpURLConnection)
                new URL(BridgePolicy.ENDPOINT).openConnection(Proxy.NO_PROXY);
        active = connection;
        try {
            if (closed) throw new IOException("This session was closed.");
            connection.setConnectTimeout(4000);
            connection.setReadTimeout(120000);
            connection.setInstanceFollowRedirects(false);
            connection.setUseCaches(false);
            connection.setRequestMethod("POST");
            connection.setDoOutput(true);
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            connection.setRequestProperty("Authorization", "Bearer " + token);
            connection.setFixedLengthStreamingMode(request.length);
            try (OutputStream stream = connection.getOutputStream()) {
                stream.write(request);
            }
            int status = connection.getResponseCode();
            if (status != 200) throw new IOException(BridgePolicy.errorFor(status));
            try (InputStream body = connection.getInputStream()) {
                JSONObject reply = new JSONObject(readBounded(body));
                String answer = reply.optString("answer", "");
                if (answer.trim().isEmpty()) throw new IOException("The PC bridge returned an empty reply.");
                return answer;
            }
        } finally {
            connection.disconnect();
            active = null;
        }
    }

    void cancel() {
        closed = true;
        HttpURLConnection connection = active;
        if (connection != null) connection.disconnect();
    }

    private static String readBounded(InputStream input) throws IOException {
        ByteArrayOutputStream output = new ByteArrayOutputStream();
        byte[] buffer = new byte[4096];
        for (int count; (count = input.read(buffer)) != -1;) {
            if (output.size() + count > BridgePolicy.MAX_REPLY_BYTES) {
                throw new IOException("The reply exceeds the app's size limit.");
            }
            output.write(buffer, 0, count);
        }
        return new String(output.toByteArray(), StandardCharsets.UTF_8);
    }
}
