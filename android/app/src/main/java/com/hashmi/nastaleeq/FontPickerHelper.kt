package com.hashmi.nastaleeq

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.Settings

/**
 * Android does not let an ordinary app set the system font, but many phones
 * ship their own font picker and read a .ttf the user picks. This helper finds
 * the closest thing to a font screen on the device and falls back gracefully.
 */
object FontPickerHelper {

    private val CANDIDATES = listOf(
        // Transsion (Infinix / Tecno / itel) — the "My Fonts" screen
        ComponentName("com.transsion.font", "com.transsion.font.FontActivity"),
        ComponentName("com.transsion.theme", "com.transsion.theme.font.FontActivity"),
        ComponentName("com.android.settings", "com.android.settings.Settings\$FontSettingsActivity"),
        // Xiaomi / Redmi
        ComponentName("com.android.thememanager", "com.android.thememanager.activity.FontDetailActivity"),
        ComponentName("com.android.thememanager", "com.android.thememanager.ThemeResourceTabActivity"),
        // Samsung
        ComponentName("com.android.settings", "com.android.settings.font.FontSettingsActivity"),
        ComponentName("com.android.settings", "com.samsung.android.settings.display.FontSettingsActivity"),
        // Realme / Oppo / Vivo / OnePlus
        ComponentName("com.coloros.font", "com.coloros.font.FontSettingsActivity"),
        ComponentName("com.oplus.font", "com.oplus.font.FontSettingsActivity"),
        ComponentName("com.vivo.fontmanager", "com.vivo.fontmanager.FontSettingsActivity")
    )

    /** Opens the phone's own font screen if there is one. Returns true on success. */
    fun open(context: Context): Boolean {
        for (component in CANDIDATES) {
            val intent = Intent().setComponent(component)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            try {
                if (intent.resolveActivity(context.packageManager) != null) {
                    context.startActivity(intent)
                    return true
                }
            } catch (_: Exception) {
            }
            // resolveActivity can lie for exported=false activities; try anyway
            try {
                context.startActivity(intent)
                return true
            } catch (_: Exception) {
            }
        }
        for (action in listOf(
            "android.settings.DISPLAY_SETTINGS",
            Settings.ACTION_DISPLAY_SETTINGS,
            Settings.ACTION_SETTINGS
        )) {
            try {
                context.startActivity(Intent(action))
                return true
            } catch (_: Exception) {
            }
        }
        return false
    }

    fun openDownloads(context: Context) {
        val intents = listOf(
            Intent(android.app.DownloadManager.ACTION_VIEW_DOWNLOADS),
            Intent(Intent.ACTION_VIEW, Uri.parse("content://downloads/public_downloads"))
        )
        for (intent in intents) {
            try {
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivity(intent)
                return
            } catch (_: Exception) {
            }
        }
    }
}
