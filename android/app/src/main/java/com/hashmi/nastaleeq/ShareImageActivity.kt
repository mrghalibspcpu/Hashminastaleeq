package com.hashmi.nastaleeq

import android.content.ContentValues
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Typeface
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.text.Layout
import android.text.StaticLayout
import android.text.TextDirectionHeuristics
import android.text.TextPaint
import android.widget.EditText
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import com.google.android.material.button.MaterialButton
import java.io.File
import java.io.FileOutputStream

/**
 * The one thing that works on every phone, rooted or not, with a font engine or
 * without: write your text in Hashmi Nastaleeq and share it as an image. Nothing
 * in the system has to change for this.
 */
class ShareImageActivity : AppCompatActivity() {

    private companion object {
        const val WIDTH = 1080
        const val PADDING = 84
        const val FOOTER = 96
        const val TEXT_SIZE = 62f
    }

    private class Theme(val label: String, val bg: Int, val ink: Int, val muted: Int)

    private val themes = listOf(
        Theme("White", 0xFFFFFFFF.toInt(), 0xFF16181F.toInt(), 0xFF7A808C.toInt()),
        Theme("Cream", 0xFFF8F1E1.toInt(), 0xFF2A2118.toInt(), 0xFF8A7A63.toInt()),
        Theme("Dark", 0xFF0F1613.toInt(), 0xFFF2F6F3.toInt(), 0xFF8FA79B.toInt())
    )

    private val fontAsset = "fonts/HashmiNastaleeq-Regular.ttf"
    private lateinit var typeface: Typeface
    private lateinit var input: EditText
    private var theme = 0

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_share)

        typeface = Typeface.createFromAsset(assets, fontAsset)
        input = findViewById(R.id.shareText)
        input.typeface = typeface
        input.textDirection = EditText.TEXT_DIRECTION_RTL

        // Shared text from WhatsApp / Chrome / any app lands here ready to draw.
        if (intent?.action == Intent.ACTION_SEND && intent.type?.startsWith("text/") == true) {
            val shared = intent.getStringExtra(Intent.EXTRA_TEXT)
            if (!shared.isNullOrBlank()) {
                input.setText(shared)
                input.setSelection(input.text.length)
            }
        }

        val white = findViewById<MaterialButton>(R.id.btnWhite)
        val cream = findViewById<MaterialButton>(R.id.btnCream)
        val dark = findViewById<MaterialButton>(R.id.btnDark)

        white.setOnClickListener { applyTheme(0) }
        cream.setOnClickListener { applyTheme(1) }
        dark.setOnClickListener { applyTheme(2) }
        applyTheme(0)

        findViewById<MaterialButton>(R.id.btnShareImage).setOnClickListener { shareImage() }
        findViewById<MaterialButton>(R.id.btnSaveImage).setOnClickListener { saveImage() }
    }

    private fun applyTheme(index: Int) {
        theme = index
        val t = themes[index]
        input.setBackgroundColor(t.bg)
        input.setTextColor(t.ink)
        input.setHintTextColor(t.muted)
    }

    /** Draws the text with our own typeface — no system font involved. */
    private fun render(): Bitmap {
        val t = themes[theme]
        val typed = input.text?.toString()?.trim()
        val text = if (typed.isNullOrBlank()) getString(R.string.sample_default) else typed

        val paint = TextPaint().apply {
            typeface = this@ShareImageActivity.typeface
            textSize = TEXT_SIZE
            color = t.ink
            isAntiAlias = true
        }
        val layout = StaticLayout.Builder
            .obtain(text, 0, text.length, paint, WIDTH - PADDING * 2)
            .setAlignment(Layout.Alignment.ALIGN_NORMAL)
            .setTextDirection(TextDirectionHeuristics.RTL)
            .setLineSpacing(26f, 1f)
            .setIncludePad(true)
            .build()

        val footPaint = TextPaint().apply {
            typeface = Typeface.create(Typeface.SANS_SERIF, Typeface.NORMAL)
            textSize = 30f
            color = t.muted
            isAntiAlias = true
        }

        val height = PADDING * 2 + layout.height + FOOTER
        val bitmap = Bitmap.createBitmap(WIDTH, height, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        canvas.drawColor(t.bg)
        canvas.save()
        canvas.translate(PADDING.toFloat(), PADDING.toFloat() - layout.topPadding.toFloat())
        layout.draw(canvas)
        canvas.restore()

        canvas.drawText(
            getString(R.string.image_footer),
            PADDING.toFloat(),
            (height - 48).toFloat(),
            footPaint
        )
        return bitmap
    }

    private fun shareImage() {
        try {
            val file = writeToCache()
            val uri = FileProvider.getUriForFile(this, "$packageName.files", file)
            val share = Intent(Intent.ACTION_SEND).apply {
                type = "image/png"
                putExtra(Intent.EXTRA_STREAM, uri)
                putExtra(Intent.EXTRA_SUBJECT, getString(R.string.share_image_title))
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(share, getString(R.string.share_image_title)))
        } catch (e: Exception) {
            toast("Share failed: ${e.message}")
        }
    }

    private fun saveImage() {
        try {
            val bitmap = render()
            val name = "HashmiNastaleeq-${System.currentTimeMillis()}.png"
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val values = ContentValues().apply {
                    put(MediaStore.Images.Media.DISPLAY_NAME, name)
                    put(MediaStore.Images.Media.MIME_TYPE, "image/png")
                    put(MediaStore.Images.Media.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/Hashmi Nastaleeq")
                    put(MediaStore.Images.Media.IS_PENDING, 1)
                }
                val resolver = contentResolver
                val uri: Uri? = resolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, values)
                if (uri != null) {
                    resolver.openOutputStream(uri)?.use { out ->
                        bitmap.compress(Bitmap.CompressFormat.PNG, 100, out)
                    }
                    values.clear()
                    values.put(MediaStore.Images.Media.IS_PENDING, 0)
                    resolver.update(uri, values, null, null)
                    toast(getString(R.string.image_saved))
                    return
                }
            }
            val dir = getExternalFilesDir(Environment.DIRECTORY_PICTURES) ?: filesDir
            val file = File(dir, name)
            FileOutputStream(file).use { bitmap.compress(Bitmap.CompressFormat.PNG, 100, it) }
            toast(getString(R.string.image_saved) + ": " + file.absolutePath)
        } catch (e: Exception) {
            toast("Save failed: ${e.message}")
        }
    }

    private fun writeToCache(): File {
        val dir = File(cacheDir, "share").apply { mkdirs() }
        val file = File(dir, "hashmi-nastaleeq.png")
        FileOutputStream(file).use { render().compress(Bitmap.CompressFormat.PNG, 100, it) }
        return file
    }

    private fun toast(msg: String) = Toast.makeText(this, msg, Toast.LENGTH_LONG).show()
}
