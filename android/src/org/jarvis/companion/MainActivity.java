package org.jarvis.companion;

import android.app.Activity;
import android.os.Bundle;
import android.text.InputFilter;
import android.text.InputType;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.net.ConnectException;
import java.net.SocketTimeoutException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final BridgeClient bridge = new BridgeClient();
    private EditText token;
    private EditText message;
    private TextView status;
    private TextView response;
    private Button send;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setFitsSystemWindows(true);
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        int pad = Math.round(20 * getResources().getDisplayMetrics().density);
        layout.setPadding(pad, pad, pad, pad);
        scroll.addView(layout);
        TextView title = new TextView(this);
        title.setText("JARVIS Companion");
        title.setTextSize(25);
        layout.addView(title);
        TextView info = new TextView(this);
        info.setText("USB test mode. Keep the JARVIS bridge and USB forwarding running on your PC. This app does not run PC commands.");
        layout.addView(info);

        token = new EditText(this);
        token.setHint("Current PC session token");
        token.setSingleLine(true);
        token.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        token.setFilters(new InputFilter[]{new InputFilter.LengthFilter(128)});
        token.setSaveEnabled(false);
        token.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        layout.addView(token);

        message = new EditText(this);
        message.setHint("Type a message");
        message.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        message.setMinLines(2);
        message.setFilters(new InputFilter[]{new InputFilter.LengthFilter(BridgePolicy.MAX_MESSAGE_CHARS)});
        message.setSaveEnabled(false);
        layout.addView(message);

        send = new Button(this);
        send.setText("Send to JARVIS");
        send.setOnClickListener(view -> submit());
        layout.addView(send);
        status = new TextView(this);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        layout.addView(status);
        response = new TextView(this);
        response.setTextIsSelectable(true);
        response.setSaveEnabled(false);
        layout.addView(response);
        setContentView(scroll);
    }

    private void submit() {
        String secret = token.getText().toString().trim();
        String text = message.getText().toString().trim();
        if (!BridgePolicy.isSessionToken(secret)) {
            token.setError("Enter the token shown by the running PC bridge.");
            return;
        }
        if (!BridgePolicy.isMessage(text)) {
            message.setError("Enter a message.");
            return;
        }
        send.setEnabled(false);
        status.setText("Waiting for the PC…");
        response.setText("");
        worker.execute(() -> {
            try {
                String answer = bridge.send(secret, text);
                show("Reply received", answer);
            } catch (ConnectException e) {
                show("Could not connect. Check USB forwarding and the running JARVIS bridge.", "");
            } catch (SocketTimeoutException e) {
                show("The PC did not reply in time. Check Ollama and try again.", "");
            } catch (java.io.IOException e) {
                String error = e.getMessage();
                show(error == null ? "Connection failed." : error, "");
            } catch (org.json.JSONException | IllegalArgumentException e) {
                show("The PC bridge response could not be read.", "");
            }
        });
    }

    private void show(String message, String answer) {
        runOnUiThread(() -> {
            if (isFinishing() || isDestroyed()) return;
            status.setText(message);
            response.setText(answer);
            send.setEnabled(true);
        });
    }

    @Override protected void onDestroy() {
        worker.shutdownNow();
        Thread cleanup = new Thread(bridge::cancel, "jarvis-bridge-cleanup");
        cleanup.start();
        super.onDestroy();
    }
}
