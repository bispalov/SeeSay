package io.github.bispalov.seesay;

import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.webkit.WebView;
import androidx.activity.EdgeToEdge;
import androidx.activity.OnBackPressedCallback;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    private static final String TALK = "io.github.bispalov.seesay.TALK";
    static volatile boolean talk = false;   // натиснули віджет «Розмова»; забирає сторінка (takeOpen)

    static Intent talk(Context c) {
        return new Intent(c, MainActivity.class).setAction(TALK).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
    }

    @Override
    protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        if (i == null || !TALK.equals(i.getAction())) return;
        talk = true;
        WebView wv = getBridge() != null ? getBridge().getWebView() : null;
        if (wv != null) wv.evaluateJavascript("window.widgetOpen&&widgetOpen()", null);   // сторінка ще вантажиться — спитає сама під час запуску
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        // Власний модуль застосунку: розпізнавання мовлення, файли, оновлення (див. SeeSayNativePlugin)
        registerPlugin(SeeSayNativePlugin.class);
        Intent i = getIntent();   // з «Недавніх» Android повторює старий намір — мікрофон сам не вмикаємо
        if (savedInstanceState == null && i != null && TALK.equals(i.getAction()) && (i.getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) == 0) talk = true;
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        // Кнопка/жест «Назад» Android: рішення приймає сам застосунок (NATIVE.back у native.js → appBack сайту):
        // закриває вікно або повертає на попередній екран. На головному екрані — згорнути застосунок.
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                WebView wv = getBridge() != null ? getBridge().getWebView() : null;
                if (wv == null) { moveTaskToBack(true); return; }
                wv.evaluateJavascript("(window.NATIVE&&NATIVE.back())?'1':'0'", v -> {
                    if (!"\"1\"".equals(v)) moveTaskToBack(true);
                });
            }
        });
    }
}
