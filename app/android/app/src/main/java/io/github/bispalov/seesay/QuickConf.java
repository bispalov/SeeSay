package io.github.bispalov.seesay;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.Locale;

/** Мова підпису й вигляд віджета (TalkWidget): сховища сайту він не бачить, копію надсилає index.html (quickSync). До першого запуску — мова телефона. */
final class QuickConf {
    final String ui, look;

    private QuickConf(Context c) {
        SharedPreferences p = prefs(c);
        ui = p.getString("ui", Locale.getDefault().getLanguage());
        look = p.getString("look", "dark");   // dark / blue / light
    }

    static QuickConf load(Context c) { return new QuickConf(c); }

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("quick", Context.MODE_PRIVATE); }

    String t(String uk, String ru, String en) { return "ru".equals(ui) ? ru : "en".equals(ui) ? en : uk; }
}
