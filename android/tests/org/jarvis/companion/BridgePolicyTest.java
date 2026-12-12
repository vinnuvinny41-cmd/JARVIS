package org.jarvis.companion;

public final class BridgePolicyTest {
    private static void expect(boolean condition, String what) {
        if (!condition) throw new AssertionError(what);
    }
    public static void main(String[] args) {
        String token = "s".repeat(32);
        expect(BridgePolicy.isSessionToken(token + "_-"), "valid session token");
        expect(!BridgePolicy.isSessionToken(token + "\n"), "no multiline values");
        expect(!BridgePolicy.isSessionToken("short"), "reject short token");
        expect(!BridgePolicy.isSessionToken("s".repeat(129)), "bound token length");
        expect(!BridgePolicy.isMessage(" \t"), "reject blank input");
        expect(!BridgePolicy.isMessage("x".repeat(4001)), "bound message length");
        expect(BridgePolicy.isMessage("अभी कितने बजे हैं?"), "preserve Hindi input");
        expect(BridgePolicy.ENDPOINT.equals("http://127.0.0.1:8765/chat"), "fixed loopback endpoint");
        expect(BridgePolicy.errorFor(401).contains("Session token rejected"), "actionable auth error");
        expect(BridgePolicy.errorFor(502).contains("Check Ollama"), "actionable model error");
        System.out.println("Android bridge policy: 10 checks passed");
    }
}
