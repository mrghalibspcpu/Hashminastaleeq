package com.hashmi.nastaleeq

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.View
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import com.google.android.material.button.MaterialButton
import java.io.File
import java.io.FileOutputStream
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

class InstallActivity : AppCompatActivity() {

    private val fontAsset = "fonts/HashmiNastaleeq-Regular.ttf"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_install)

        val rooted = hasRoot()
        findViewById<TextView>(R.id.rootStatus).text =
            getString(if (rooted) R.string.root_yes else R.string.root_no)

        val magisk = findViewById<MaterialButton>(R.id.btnMagisk)
        magisk.visibility = if (rooted) View.VISIBLE else View.GONE
        magisk.setOnClickListener { createMagiskModule() }

        findViewById<MaterialButton>(R.id.btnHowTo).setOnClickListener {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(
                "https://mrghalibspcpu.github.io/Hashminastaleeq/install.html")))
        }

        findViewById<TextView>(R.id.steps).text = getString(if (rooted)
            R.string.steps_root else R.string.steps_noroot)
    }

    /** A conservative root check: su in the usual paths, or an su binary on PATH. */
    private fun hasRoot(): Boolean {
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

    /**
     * Builds a flashable Magisk module that swaps Android's Nastaliq font file
     * for this one, then hands the zip to the Magisk app.
     */
    private fun createMagiskModule() {
        try {
            val out = File(cacheDir, "hashmi-nastaleeq-magisk.zip")
            ZipOutputStream(FileOutputStream(out)).use { zip ->
                zip.putNextEntry(ZipEntry("module.prop"))
                zip.write("""
                    id=hashmi_nastaleeq
                    name=Hashmi Nastaleeq (Urdu)
                    version=v1.0.0
                    versionCode=1
                    author=Syed Sakhir Hashmi
                    description=Replaces the system Urdu (Nastaliq) font with Hashmi Nastaleeq.
                """.trimIndent().toByteArray())
                zip.closeEntry()

                // Android renders Urdu with this file; replacing its contents is
                // enough, the name in fonts.xml stays the same.
                val targets = listOf(
                    "system/fonts/NotoNastaliqUrdu-Regular.ttf",
                    "system/fonts/NotoNastaliqUrdu-Bold.ttf"
                )
                val bytes = assets.open(fontAsset).use { it.readBytes() }
                for (target in targets) {
                    zip.putNextEntry(ZipEntry(target))
                    zip.write(bytes)
                    zip.closeEntry()
                }

                zip.putNextEntry(ZipEntry("README.txt"))
                zip.write("""
                    Hashmi Nastaleeq — system Urdu font module
                    Typeface by Syed Sakhir Hashmi. SIL Open Font License 1.1.

                    Install: Magisk app -> Modules -> Install from storage -> pick this zip.
                    Reboot. To undo: remove the module and reboot.
                """.trimIndent().toByteArray())
                zip.closeEntry()
            }

            val uri = FileProvider.getUriForFile(this, "$packageName.files", out)
            val share = Intent(Intent.ACTION_SEND).apply {
                type = "application/zip"
                putExtra(Intent.EXTRA_STREAM, uri)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(share, getString(R.string.btn_magisk)))
            Toast.makeText(this, R.string.module_ready, Toast.LENGTH_LONG).show()
        } catch (e: Exception) {
            Toast.makeText(this, "Module failed: ${e.message}", Toast.LENGTH_LONG).show()
        }
    }
}
