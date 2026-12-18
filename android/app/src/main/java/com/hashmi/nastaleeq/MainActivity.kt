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
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import com.google.android.material.button.MaterialButton
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import java.io.File
import java.io.FileOutputStream

class MainActivity : AppCompatActivity() {

    private val fontAsset = "fonts/HashmiNastaleeq-Regular.ttf"
    private lateinit var typeface: Typeface

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        typeface = Typeface.createFromAsset(assets, fontAsset)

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

        findViewById<MaterialButton>(R.id.btnSystem).setOnClickListener {
            startActivity(Intent(this, InstallActivity::class.java))
        }

        findViewById<MaterialButton>(R.id.btnDirect).setOnClickListener {
            startActivity(Intent(this, DirectInstallActivity::class.java))
        }

        findViewById<MaterialButton>(R.id.btnPhoneFont).setOnClickListener {
            addToPhoneFonts()
        }

        findViewById<MaterialButton>(R.id.btnExport).setOnClickListener {
            exportToDownloads()
        }

        findViewById<MaterialButton>(R.id.btnShare).setOnClickListener {
            shareFont()
        }
    }

    /**
     * The no-root path that actually works on phones with their own font picker
     * (Infinix/Tecno/itel, Xiaomi, Realme, Oppo, Vivo, Samsung…): put the .ttf
     * where the picker can see it, then jump straight to that screen.
     */
    private fun addToPhoneFonts() {
        val saved = exportToDownloads()
        val message = if (saved) getString(R.string.sheet_body_saved)
                      else getString(R.string.sheet_body_failed)
        MaterialAlertDialogBuilder(this)
            .setTitle(R.string.sheet_title)
            .setMessage(message)
            .setPositiveButton(R.string.btn_open_fonts) { _, _ ->
                if (!FontPickerHelper.open(this)) toast(getString(R.string.no_font_screen))
            }
            .setNeutralButton(R.string.btn_send_font_app) { _, _ ->
                sendToFontApp()
            }
            .setNegativeButton(R.string.close, null)
            .show()
    }

    /**
     * Hands the font file to a font-installer app (zFont and friends) so the user
     * can apply it exactly the way they applied their previous font.
     */
    private fun sendToFontApp() {
        try {
            val dir = File(cacheDir, "share").apply { mkdirs() }
            val file = File(dir, "HashmiNastaleeq-Regular.ttf")
            if (!file.exists()) {
                FileOutputStream(file).use { out -> assets.open(fontAsset).use { it.copyTo(out) } }
            }
            val uri: Uri = FileProvider.getUriForFile(this, "$packageName.files", file)
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "font/ttf"
                putExtra(Intent.EXTRA_STREAM, uri)
                putExtra(Intent.EXTRA_SUBJECT, "Hashmi Nastaleeq")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            val zfont = packageManager.queryIntentActivities(intent, 0)
                .firstOrNull { it.activityInfo.packageName.contains("zfont", true) }
            if (zfont != null) intent.setPackage(zfont.activityInfo.packageName)
            startActivity(Intent.createChooser(intent, getString(R.string.btn_send_font_app)))
        } catch (e: Exception) {
            toast("Share failed: ${e.message}")
        }
    }

    /** Copy the bundled font into the user's Downloads folder. */
    private fun exportToDownloads(): Boolean {
        try {
            val name = "HashmiNastaleeq-Regular.ttf"
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val values = ContentValues().apply {
                    put(MediaStore.Downloads.DISPLAY_NAME, name)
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
                    toast(getString(R.string.exported))
                    return true
                }
            }
            val dir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: filesDir
            val file = File(dir, name)
            FileOutputStream(file).use { out -> assets.open(fontAsset).use { it.copyTo(out) } }
            toast(getString(R.string.exported) + ": " + file.absolutePath)
            return true
        } catch (e: Exception) {
            toast("Export failed: ${e.message}")
            return false
        }
    }

    /** Share the font file with any other app. */
    private fun shareFont() {
        try {
            val dir = File(cacheDir, "share").apply { mkdirs() }
            val file = File(dir, "HashmiNastaleeq-Regular.ttf")
            if (!file.exists()) {
                FileOutputStream(file).use { out -> assets.open(fontAsset).use { it.copyTo(out) } }
            }
            val uri: Uri = FileProvider.getUriForFile(this, "$packageName.files", file)
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "font/ttf"
                putExtra(Intent.EXTRA_STREAM, uri)
                putExtra(Intent.EXTRA_SUBJECT, "Hashmi Nastaleeq — Urdu nastaleeq font")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(intent, getString(R.string.btn_share)))
        } catch (e: Exception) {
            toast("Share failed: ${e.message}")
        }
    }

    private fun toast(msg: String) = Toast.makeText(this, msg, Toast.LENGTH_LONG).show()
}
