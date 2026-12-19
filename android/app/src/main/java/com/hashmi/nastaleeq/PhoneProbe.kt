package com.hashmi.nastaleeq

import android.content.Context
import android.os.Build
import java.io.File

/**
 * What can *this* phone actually do with a font? Android gives no universal
 * answer — an ordinary app can never write the system font, so each maker keeps
 * its own door. This probe finds the doors that exist here and says so plainly
 * instead of pretending every phone behaves like the last one.
 */
object PhoneProbe {

    data class Finding(val ok: Boolean?, val title: String, val detail: String)

    data class Report(val device: String, val verdict: String, val findings: List<Finding>)

    private val TRANSsion = listOf(
        "com.transsion.magicfont",
        "com.transsion.hithemes",
        "com.transsion.theme",
        "com.transsion.font"
    )

    fun report(context: Context): Report {
        val pm = context.packageManager
        fun installed(pkg: String) = try {
            pm.getPackageInfo(pkg, 0)
            true
        } catch (e: Exception) {
            false
        }

        val findings = mutableListOf<Finding>()

        val transsion = TRANSsion.filter { installed(it) }
        findings += if (transsion.isNotEmpty()) {
            Finding(
                true,
                "Phone's own font folder (Hi Theme / MagicFonts)",
                "Is phone par milta hai. App apni file wahan rakh sakti hai aur My fonts usay laga sakta hai — koi doosri app nahi chahiye."
            )
        } else {
            Finding(
                null,
                "Phone's own font folder (Hi Theme / MagicFonts)",
                "Yeh folder sirf Infinix / Tecno / itel (Transsion) phones par hota hai. Is phone par nahi mila."
            )
        }

        val xiaomi = installed("com.android.thememanager")
        val samsung = Build.MANUFACTURER.equals("samsung", true) || installed("com.samsung.android.themestore")
        val oppo = installed("com.coloros.font") || installed("com.oplus.font")
        val vivo = installed("com.vivo.fontmanager")
        val themeStore = xiaomi || samsung || oppo || vivo

        findings += if (themeStore) {
            val which = when {
                xiaomi -> "Xiaomi (Themes → Fonts)"
                samsung -> "Samsung (Settings → Display → Font size and style)"
                oppo -> "Oppo / Realme (Display → Font)"
                else -> "Vivo (Display → Font)"
            }
            Finding(
                true,
                "Font store / picker: $which",
                "Yahan sirf store ke fonts list hote hain. Aap ki apni .ttf aksar nahi dikhti — is liye wahan “Import / +” ho to try karein, warna file ko kisi app (Canva, Word, editor) mein istemal karein."
            )
        } else {
            Finding(null, "Font store / picker", "Koi alag font screen nahi mila — matlab yeh stock Android jaisa phone hai.")
        }

        val zfont = installed("com.htetznaing.zfont2") || installed("com.htetznaing.zfont")
        findings += Finding(
            zfont,
            "Font installer app (zFont)",
            if (zfont) "Maujood hai — us se bhi apply ho sakta hai (kuch phones par woh zFile/Shizuku maangta hai)."
            else "Nahi hai — is app ko us ki zaroorat nahi."
        )

        val root = isRooted()
        findings += Finding(
            root,
            "Root",
            if (root) "Hai — Magisk module se asli system font badal sakta hai (poore phone par)."
            else "Nahi — is liye system font ko permanently badalna mumkin nahi (yeh Android ka rule hai, kisi app ki kami nahi)."
        )

        val verdict = when {
            root -> "Sab se asli rasta: Magisk module (system font replace)."
            transsion.isNotEmpty() -> "Sab se tez: “Apply on this phone” → phone ka font folder."
            zfont -> "zFont se apply karein, ya file ko apni pasand ki app mein istemal karein."
            themeStore -> "Store ka font picker try karein; warna file ko app mein istemal karein."
            else -> "Is phone par baghair root system font nahi badalta. Font phir bhi kaam ka hai: app mein preview, aur .ttf kisi bhi app (Canva, Word, video editor) mein."
        }

        val device = "${Build.MANUFACTURER} ${Build.MODEL} · Android ${Build.VERSION.RELEASE}"
        return Report(device, verdict, findings)
    }

    private fun isRooted(): Boolean {
        val paths = listOf(
            "/system/bin/su", "/system/xbin/su", "/sbin/su", "/su/bin/su",
            "/data/local/xbin/su", "/data/local/bin/su", "/system/sd/xbin/su",
            "/system/bin/failsafe/su", "/data/adb/magisk"
        )
        if (paths.any { File(it).exists() }) return true
        return try {
            val p = Runtime.getRuntime().exec(arrayOf("which", "su"))
            p.inputStream.bufferedReader().readText().trim().isNotEmpty()
        } catch (e: Exception) {
            false
        }
    }
}
