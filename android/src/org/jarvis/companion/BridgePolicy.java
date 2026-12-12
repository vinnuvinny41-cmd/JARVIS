package org.jarvis.companion;

import java.util.regex.Pattern;

/** Fixed local endpoint and limits shared by the UI and transport. */
final class BridgePolicy {
    static final String ENDPOINT = "http://127.0.0.1:8765/chat";
    static final int MAX_MESSAGE_CHARS = 4000;
    static final int MAX_REQUEST_BYTES = 16384;
    static final int MAX_REPLY_BYTES = 65536;
    private static final Pattern TOKEN = Pattern.compile("[A-Za-z0-9_-]{32,128}");

    static boolean isSessionToken(String value) {
        return value != null && TOKEN.matcher(value).matches();
    }

    static boolean isMessage(String value) {
        return value != null && !value.trim().isEmpty() && value.length() <= MAX_MESSAGE_CHARS;
    }

    static String errorFor(int status) {
        switch (status) {
            case 401: return "Session token rejected. Enter the current token from JARVIS on your PC.";
            case 400:
            case 413: return "The PC rejected the message. Try a shorter message.";
            case 502: return "The PC bridge could not get an answer. Check Ollama on the PC.";
            default: return "The PC bridge returned HTTP " + status + ".";
        }
    }

    private BridgePolicy() {}
}
