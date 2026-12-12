package org.jarvis.companion;

import java.io.IOException;

public final class BridgeClientTest {
    public static void main(String[] args) throws Exception {
        BridgeClient client = new BridgeClient();
        String token = System.getenv("JARVIS_FIXTURE_TOKEN");
        String message = "अभी कितने बजे हैं?";
        String answer = client.send(token, message);
        if (!answer.equals("fixture: " + message)) throw new AssertionError("Unexpected reply: " + answer);
        try {
            client.send("x".repeat(43), "Not authorized");
            throw new AssertionError("Invalid token accepted");
        } catch (IOException e) {
            if (!e.getMessage().startsWith("Session token rejected.")) throw e;
        }
        System.out.println("Desktop bridge round trip: Unicode reply and invalid-token rejection passed");
    }
}
