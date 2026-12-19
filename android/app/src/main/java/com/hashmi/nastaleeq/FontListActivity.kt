package com.hashmi.nastaleeq

import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import com.google.android.material.button.MaterialButton
import java.io.File
import java.io.FileOutputStream
import java.io.RandomAccessFile
import java.util.zip.ZipFile

/**
 * Read-only look at how a phone builds its font list.
 *
 * On several makers the names in the font screen come from tiny font packages
 * installed on the device, so listing those packages shows what the list is made
 * of — and whether this phone could ever show a new entry.
 */
class FontListActivity : AppCompatActivity() {

    private data class Entry(
        val pkg: String,
        val label: String,
        val hasFontAsset: Boolean,
        val assetNames: List<String>,
        val sizeKb: Long
    )

    private lateinit var list: LinearLayout
    private lateinit var status: TextView
    private lateinit var scanButton: MaterialButton
    private lateinit var reportButton: MaterialButton
    private val found = mutableListOf<Entry>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_fontlist)

        list = findViewById(R.id.fontList)
        status = findViewById(R.id.fontListStatus)
        scanButton = findViewById(R.id.btnScan)
        reportButton = findViewById(R.id.btnFontReport)

        scanButton.setOnClickListener { scan() }
        reportButton.visibility = android.view.View.GONE
        reportButton.setOnClickListener { shareReport() }

        scan()
    }

    private fun scan() {
        list.removeAllViews()
        found.clear()
        status.text = getString(R.string.fontlist_scanning)
        Thread {
            val result = mutableListOf<Entry>()
            try {
                val pm = packageManager
                for (info in pm.getInstalledPackages(0)) {
                    val pkg = info.packageName
                    val app = info.applicationInfo
                    val label = app?.let {
                        runCatching { pm.getApplicationLabel(it).toString() }.getOrDefault(pkg)
                    } ?: pkg
                    val looksLikeFont = pkg.contains("font", true) ||
                        label.contains("font", true) ||
                        pkg.startsWith("com.monotype") ||
                        pkg.startsWith("com.transsion.magicfont")
                    val assets = fontAssetsOf(app?.sourceDir)
                    if (!looksLikeFont && assets.isEmpty()) continue
                    val size = app?.let { File(it.sourceDir).length() / 1024 } ?: 0
                    result += Entry(pkg, label, assets.isNotEmpty(), assets, size)
                }
            } catch (e: Exception) {
                // reported as empty
            }
            runOnUiThread { render(result) }
        }.start()
    }

    /** Names of .ttf/.otf entries inside another app's APK, if it can be read. */
    private fun fontAssetsOf(path: String?): List<String> {
        if (path == null) return emptyList()
        return try {
            RandomAccessFile(path, "r").close()
            ZipFile(path).use { zip ->
                zip.entries().asSequence()
                    .map { it.name }
                    .filter { it.endsWith(".ttf", true) || it.endsWith(".otf", true) }
                    .take(6)
                    .toList()
            }
        } catch (e: Exception) {
            emptyList()
        }
    }

    private fun render(result: List<Entry>) {
        found.addAll(result)
        status.text = if (result.isEmpty()) getString(R.string.fontlist_empty)
                      else getString(R.string.fontlist_count, result.size)

        for (entry in result.sortedBy { it.pkg }) {
            val detail = buildString {
                append(entry.pkg)
                append(" · ").append(entry.sizeKb).append(" KB")
                if (entry.hasFontAsset) append(" · fonts inside: ").append(entry.assetNames.size)
            }
            list.addView(TextView(this).apply {
                text = detail
                textSize = 12f
                setPadding(0, 6, 0, 10)
                setTextColor(0xFF3A3F4C.toInt())
            })
        }
        reportButton.visibility = if (result.isEmpty()) android.view.View.GONE
                                  else android.view.View.VISIBLE
    }

    private fun shareReport() {
        val sb = StringBuilder()
        sb.appendLine("Hashmi Nastaleeq — font package report")
        sb.appendLine("Device: ${Build.MANUFACTURER} ${Build.MODEL}")
        sb.appendLine("Android ${Build.VERSION.RELEASE} (SDK ${Build.VERSION.SDK_INT})")
        sb.appendLine("App ${getString(R.string.version_line)}")
        sb.appendLine()
        for (e in found) {
            sb.appendLine("${e.pkg}  [${e.label}]  ${e.sizeKb} KB")
            if (e.assetNames.isNotEmpty()) sb.appendLine("    fonts: ${e.assetNames.joinToString()}")
        }
        try {
            val file = File(cacheDir, "hashmi-font-packages.txt")
            FileOutputStream(file).use { it.write(sb.toString().toByteArray()) }
            val uri = FileProvider.getUriForFile(this, "$packageName.files", file)
            val share = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_STREAM, uri)
                putExtra(Intent.EXTRA_SUBJECT, "Hashmi Nastaleeq — font packages")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(share, getString(R.string.fontlist_report)))
        } catch (e: Exception) {
            Toast.makeText(this, "Report failed: ${e.message}", Toast.LENGTH_LONG).show()
        }
    }
}
