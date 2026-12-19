package com.hashmi.nastaleeq

import android.content.ContentValues
import android.content.Intent
import android.graphics.Typeface
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.widget.EditText
import android.widget.SeekBar
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import com.google.android.material.button.MaterialButton
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import java.io.File
import java.io.FileOutputStream

class MainActivity : AppCompatActivity() {

    private companion object {
        const val FONT_FILE = "HashmiNastaleeq-Regular.ttf"

        // Font installer apps the user may already have (see <queries> in the manifest).
        val FONT_APPS = listOf("com.htetznaing.zfont2", "com.htetznaing.zfont")

        // Phones whose own font screen reads a folder we can write to (Infinix,
        // Tecno, itel). There we do the whole job ourselves — no other app.
        val FONT_FOLDER_APPS = listOf(
            "com.transsion.magicfont",
            "com.transsion.hithemes",
            "com.transsion.theme"
        )
    }

    private val fontAsset = "fonts/HashmiNastaleeq-Regular.ttf"
    private lateinit var typeface: Typeface
    private var fontApp: String? = null
    private var hasFontFolder = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        typeface = Typeface.createFromAsset(assets, fontAsset)
        fontApp = installedFontApp()
        hasFontFolder = FONT_FOLDER_APPS.any { installed(it) }

        val preview = findViewById<EditText>(R.id.preview)
        preview.typeface = typeface
        preview.textDirection = EditText.TEXT_DIRECTION_RTL

        val size = findViewById<SeekBar>(R.id.size)
        size.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(sb: SeekBar?, progress: Int, fromUser: Boolean) {
                preview.textSize = 16f + progress
            }
            override fun onStartTrackingTouch(sb: SeekBar?) {}
            override fun onStopTrackingTouch(sb: SeekBar?) {}
        })
        preview.textSize = 16f + size.progress

        findViewById<MaterialButton>(R.id.sample1).setOnClickListener {
            preview.setText(R.string.sample_default)
        }
        findViewById<MaterialButton>(R.id.sample2).setOnClickListener {
            preview.setText("نستعلیق خطاطی کا حسن")
        }
        findViewById<MaterialButton>(R.id.sample3).setOnClickListener {
            preview.setText("کتاب طوطا ھمارا محبت")
        }

        val heroSub = findViewById<TextView>(R.id.heroSub)
        heroSub.setText(
            when {
                hasFontFolder -> R.string.hero_sub_phone_folder
                fontApp != null -> R.string.hero_sub_zfont
                else -> R.string.hero_sub_direct
            }
        )

        findViewById<MaterialButton>(R.id.btnHero).setOnClickListener { oneTap() }

        findViewById<MaterialButton>(R.id.btnSystem).setOnClickListener {
            startActivity(Intent(this, InstallActivity::class.java))
        }

        findViewById<MaterialButton>(R.id.btnDirect).setOnClickListener {
            startActivity(Intent(this, DirectInstallActivity::class.java))
        }

        findViewById<MaterialButton>(R.id.btnCheck).setOnClickListener { showPhoneCheck() }

        findViewById<MaterialButton>(R.id.btnFontList).setOnClickListener {
            startActivity(Intent(this, FontListActivity::class.java))
        }

        findViewById<MaterialButton>(R.id.btnPhoneFont).setOnClickListener {
            addToPhoneFonts()
        }

        findViewById<MaterialButton>(R.id.btnExport).setOnClickListener {
            exportToDownloads()
        }

        findViewById<MaterialButton>(R.id.btnImage).setOnClickListener {
            startActivity(Intent(this, ShareImageActivity::class.java))
        }

        findViewById<MaterialButton>(R.id.btnShare).setOnClickListener {
            shareFont()
        }
    }

    /**
     * The whole point of the app: one tap. It saves the font and either hands it
     * to the font-installer the user already has (zFont — the fastest thing that
     * works on their phone) or, if there is none, opens the direct folder route.
     */
    private fun oneTap() {
        exportToDownloads(silent = true)
        when {
            // The phone keeps its fonts in a folder we can write to: do it all here.
            hasFontFolder -> {
                toast(getString(R.string.hero_hint_direct))
                startActivity(Intent(this, DirectInstallActivity::class.java))
            }
            fontApp != null -> {
                toast(getString(R.string.hero_hint_zfont))
                sendToFontApp(fontApp)
            }
            else -> addToPhoneFonts()
        }
    }

    /**
     * Says honestly what this particular phone can do — the fonts screen on a
     * Tecno is nothing like the one on a Pixel, and pretending otherwise just
     * wastes the user's time.
     */
    private fun showPhoneCheck() {
        val report = PhoneProbe.report(this)
        val body = StringBuilder()
        body.appendLine(report.device).appendLine()
        for (f in report.findings) {
            val mark = when (f.ok) {
                true -> getString(R.string.check_yes)
                false -> getString(R.string.check_no)
                else -> getString(R.string.check_maybe)
            }
            body.appendLine("$mark  ${f.title}").appendLine("      ${f.detail}").appendLine()
        }
        body.append(getString(R.string.check_verdict, report.verdict))

        MaterialAlertDialogBuilder(this)
            .setTitle(R.string.check_title)
            .setMessage(body.toString().trim())
            .setPositiveButton(R.string.close, null)
            .show()
    }

    /**
     * The no-root path that works on phones with their own font picker
     * (Xiaomi Themes → Fonts, Realme / Oppo / Vivo Display → Font, and the
     * “+” tile that opens a file browser where it exists).
     */
    private fun addToPhoneFonts() {
        val saved = exportToDownloads(silent = true)
        val message = if (saved) getString(R.string.sheet_body_saved)
                      else getString(R.string.sheet_body_failed)
        MaterialAlertDialogBuilder(this)
            .setTitle(R.string.sheet_title)
            .setMessage(message)
            .setPositiveButton(R.string.btn_open_fonts) { _, _ ->
                if (!FontPickerHelper.open(this)) toast(getString(R.string.no_font_screen))
            }
            .setNeutralButton(R.string.btn_send_font_app) { _, _ ->
                sendToFontApp(fontApp)
            }
            .setNegativeButton(R.string.close, null)
            .show()
    }

    /**
     * Hands the font file to a font-installer app. If the app has its own
     * “open a font file” screen we go straight there; otherwise a normal share,
     * already aimed at that app so the user does not have to pick it.
     */
    private fun sendToFontApp(app: String? = fontApp) {
        try {
            val uri = sharedFontUri()

            if (app != null) {
                val direct = Intent(Intent.ACTION_VIEW).apply {
                    setDataAndType(uri, "font/ttf")
                    addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    setPackage(app)
                }
                if (direct.resolveActivity(packageManager) != null) {
                    startActivity(direct)
                    return
                }
            }

            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "font/ttf"
                putExtra(Intent.EXTRA_STREAM, uri)
                putExtra(Intent.EXTRA_SUBJECT, "Hashmi Nastaleeq")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                if (app != null) setPackage(app)
            }
            startActivity(Intent.createChooser(intent, getString(R.string.btn_send_font_app)))
        } catch (e: Exception) {
            toast("Share failed: ${e.message}")
        }
    }

    /** Copy the bundled font into the user's Downloads folder. */
    private fun exportToDownloads(silent: Boolean = false): Boolean {
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val values = ContentValues().apply {
                    put(MediaStore.Downloads.DISPLAY_NAME, FONT_FILE)
                    put(MediaStore.Downloads.MIME_TYPE, "font/ttf")
                    put(MediaStore.Downloads.IS_PENDING, 1)
                }
                val resolver = contentResolver
                val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)
                if (uri != null) {
                    resolver.openOutputStream(uri)?.use { out ->
                        assets.open(fontAsset).use { it.copyTo(out) }
                    }
                    values.clear()
                    values.put(MediaStore.Downloads.IS_PENDING, 0)
                    resolver.update(uri, values, null, null)
                    if (!silent) toast(getString(R.string.exported))
                    return true
                }
            }
            val dir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: filesDir
            val file = File(dir, FONT_FILE)
            FileOutputStream(file).use { out -> assets.open(fontAsset).use { it.copyTo(out) } }
            if (!silent) toast(getString(R.string.exported) + ": " + file.absolutePath)
            return true
        } catch (e: Exception) {
            if (!silent) toast("Export failed: ${e.message}")
            return false
        }
    }

    /** Share the font file with any other app. */
    private fun shareFont() {
        try {
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "font/ttf"
                putExtra(Intent.EXTRA_STREAM, sharedFontUri())
                putExtra(Intent.EXTRA_SUBJECT, "Hashmi Nastaleeq — Urdu nastaleeq font")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(intent, getString(R.string.btn_share)))
        } catch (e: Exception) {
            toast("Share failed: ${e.message}")
        }
    }

    private fun sharedFontUri(): Uri {
        val dir = File(cacheDir, "share").apply { mkdirs() }
        val file = File(dir, FONT_FILE)
        if (!file.exists()) {
            FileOutputStream(file).use { out -> assets.open(fontAsset).use { it.copyTo(out) } }
        }
        return FileProvider.getUriForFile(this, "$packageName.files", file)
    }

    /** The installer app the user already has, if any (manifest <queries> lets us ask). */
    private fun installedFontApp(): String? = FONT_APPS.firstOrNull { installed(it) }

    private fun installed(pkg: String): Boolean = try {
        packageManager.getPackageInfo(pkg, 0)
        true
    } catch (e: Exception) {
        false
    }

    private fun toast(msg: String) = Toast.makeText(this, msg, Toast.LENGTH_LONG).show()
}
