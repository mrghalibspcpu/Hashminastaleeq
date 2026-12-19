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
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import java.io.File
import java.io.FileOutputStream
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

/**
 * The only route that really replaces the system font: root. This screen builds
 * a systemless module and, when a root manager is present, installs it in one tap
 * (Magisk, KernelSU or APatch) instead of sending the user hunting through apps.
 */
class InstallActivity : AppCompatActivity() {

    private val fontAsset = "fonts/HashmiNastaleeq-Regular.ttf"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_install)

        val manager = rootManager()
        val rooted = manager != null || hasRoot()

        findViewById<TextView>(R.id.rootStatus).text = when {
            manager != null -> getString(R.string.root_yes_manager, manager)
            rooted -> getString(R.string.root_yes)
            else -> getString(R.string.root_no)
        }

        val install = findViewById<MaterialButton>(R.id.btnMagisk)
        install.visibility = if (rooted) View.VISIBLE else View.GONE
        install.setOnClickListener { installModule(manager) }

        findViewById<MaterialButton>(R.id.btnHowTo).setOnClickListener {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(
                "https://mrghalibspcpu.github.io/Hashminastaleeq/install.html")))
        }

        findViewById<TextView>(R.id.steps).text = getString(if (rooted)
            R.string.steps_root else R.string.steps_noroot)
    }

    // ------------------------------------------------------------------- root

    /** Which root solution is installed, if any. */
    private fun rootManager(): String? = when {
        File("/data/adb/magisk").exists() || File("/sbin/magisk").exists() -> "Magisk"
        File("/data/adb/ksu").exists() -> "KernelSU"
        File("/data/adb/ap").exists() -> "APatch"
        else -> null
    }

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

    /** Runs a command as root and returns its output (empty on failure). */
    private fun su(command: String): String = try {
        val process = ProcessBuilder("su", "-c", command).redirectErrorStream(true).start()
        val out = process.inputStream.bufferedReader().readText().trim()
        process.waitFor()
        out
    } catch (e: Exception) {
        ""
    }

    // ---------------------------------------------------------------- module

    /**
     * Flashable systemless module that swaps Android's Nastaliq font file for
     * this one. Same zip works for Magisk, KernelSU and APatch.
     */
    private fun buildModule(): File {
        val out = File(cacheDir, "hashmi-nastaleeq-module.zip")
        ZipOutputStream(FileOutputStream(out)).use { zip ->
            zip.putNextEntry(ZipEntry("module.prop"))
            zip.write("""
                id=hashmi_nastaleeq
                name=Hashmi Nastaleeq (Urdu)
                version=v1.9.0
                versionCode=9
                author=Syed Sakhir Hashmi
                description=Replaces the system Urdu (Nastaliq) font with Hashmi Nastaleeq. Typeface by Syed Sakhir Hashmi, SIL OFL 1.1.
            """.trimIndent().toByteArray())
            zip.closeEntry()

            // Android renders Urdu with these files; keeping the names keeps
            // fonts.xml happy.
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

                Install: Magisk / KernelSU / APatch -> Modules -> Install from storage -> pick this zip.
                Reboot. To undo: remove the module and reboot.
            """.trimIndent().toByteArray())
            zip.closeEntry()
        }
        return out
    }

    private fun installModule(manager: String?) {
        val zipFile = try {
            buildModule()
        } catch (e: Exception) {
            toast("Module failed: ${e.message}")
            return
        }

        val path = zipFile.absolutePath
        // Every root manager can read /data/local/tmp; app-private paths are hit or miss.
        val staged = "/data/local/tmp/hashmi-nastaleeq-module.zip"
        su("cp \"$path\" $staged && chmod 644 $staged")

        val output = when (manager) {
            "KernelSU" -> su("ksud module install $staged")
            "APatch" -> su("apd module install $staged")
            else -> su("magisk --install-module $staged")
        }
        val success = output.contains("success", true) || output.contains("done", true) ||
            output.contains("Installing", true) || output.isEmpty()

        MaterialAlertDialogBuilder(this)
            .setTitle(if (success) R.string.module_installed_title else R.string.module_failed_title)
            .setMessage(
                if (success) getString(R.string.module_installed_body)
                else getString(R.string.module_failed_body, output.take(400))
            )
            .setPositiveButton(if (success) R.string.reboot_now else R.string.btn_magisk) { _, _ ->
                if (success) su("reboot") else shareModule(zipFile)
            }
            .setNegativeButton(R.string.close, null)
            .show()
    }

    /** Fallback: hand the zip to the root manager app. */
    private fun shareModule(zipFile: File) {
        try {
            val uri = FileProvider.getUriForFile(this, "$packageName.files", zipFile)
            val share = Intent(Intent.ACTION_SEND).apply {
                type = "application/zip"
                putExtra(Intent.EXTRA_STREAM, uri)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(share, getString(R.string.btn_magisk)))
        } catch (e: Exception) {
            toast("Share failed: ${e.message}")
        }
    }

    private fun toast(msg: String) = Toast.makeText(this, msg, Toast.LENGTH_LONG).show()
}
