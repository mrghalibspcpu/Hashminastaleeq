package com.hashmi.nastaleeq

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.provider.DocumentsContract
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.documentfile.provider.DocumentFile
import com.google.android.material.button.MaterialButton
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Direct apply for phones whose own font screen reads a folder on storage
 * (Infinix / Tecno / itel with MagicFonts or Hi Theme / XTheme).
 *
 * No root, no zFont: the user grants this app access to that one folder with
 * Android's own folder picker (SAF), we back up the font they already
 * downloaded and write Hashmi Nastaleeq over it, then their own "My fonts"
 * screen applies it. Same trick as zFont's Infinix method, done here.
 */
class DirectInstallActivity : AppCompatActivity() {

    private companion object {
        const val PREFS = "direct_install"
        const val KEY_TREE = "tree_uri"
        const val KEY_BACKUP = "backup_file"
        const val KEY_TARGET = "target_uri"
        const val KEY_TARGET_NAME = "target_name"
        const val FONT_NAME = "HashmiNastaleeq-Regular.ttf"
        const val EXTERNAL_STORAGE_AUTHORITY = "com.android.externalstorage.documents"

        // Folders used by the Transsion (Infinix/Tecno/itel) font engine, newest first.
        val CANDIDATES = listOf(
            "primary:Android/data/com.transsion.magicfont/files/MagicFonts/download/fonts/en",
            "primary:Android/data/com.transsion.magicfont/files/MagicFonts/download/fonts",
            "primary:MagicFonts/download/fonts/en",
            "primary:MagicFonts/download/fonts"
        )
    }

    private val fontAsset = "fonts/HashmiNastaleeq-Regular.ttf"

    private lateinit var status: TextView
    private lateinit var list: LinearLayout
    private lateinit var btnCopyNew: MaterialButton
    private lateinit var btnRestore: MaterialButton
    private var treeUri: Uri? = null
    private var autoInstall = false

    private val pickFolder =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
            val uri = result.data?.data ?: return@registerForActivityResult
            try {
                contentResolver.takePersistableUriPermission(
                    uri,
                    Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
                )
            } catch (_: Exception) {
                // Some pickers hand out a read-only grant; writing then fails with a clear message.
            }
            treeUri = uri
            prefs().edit().putString(KEY_TREE, uri.toString()).apply()
            autoInstall = true
            refresh()
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_direct)

        status = findViewById(R.id.directStatus)
        list = findViewById(R.id.directList)
        btnCopyNew = findViewById(R.id.btnCopyNew)
        btnRestore = findViewById(R.id.btnRestore)

        findViewById<TextView>(R.id.directPath).text = CANDIDATES[0].removePrefix("primary:")

        findViewById<MaterialButton>(R.id.btnPick).setOnClickListener { chooseFolder() }
        findViewById<MaterialButton>(R.id.btnTheme).setOnClickListener {
            if (!FontPickerHelper.open(this)) toast(getString(R.string.no_font_screen))
        }
        btnCopyNew.setOnClickListener { copyAsNew() }
        btnRestore.setOnClickListener { restoreOriginal() }

        btnCopyNew.visibility = View.INVISIBLE

        prefs().getString(KEY_TREE, null)?.let { saved ->
            runCatching { Uri.parse(saved) }.getOrNull()?.let {
                treeUri = it
                try {
                    contentResolver.takePersistableUriPermission(
                        it,
                        Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
                    )
                } catch (_: Exception) {
                }
            }
        }

        syncRestoreButton()
        refresh()

        // First run: go straight to Android's folder picker, already aimed at the
        // MagicFonts folder, so there is nothing to hunt for.
        if (treeUri == null) chooseFolder()
    }

    // ---------------------------------------------------------------- step 1/2

    private fun chooseFolder() {
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).apply {
            addFlags(
                Intent.FLAG_GRANT_READ_URI_PERMISSION or
                    Intent.FLAG_GRANT_WRITE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PREFIX_URI_PERMISSION
            )
            // Land the picker on the MagicFonts folder when the phone allows it.
            val start = treeUri ?: runCatching {
                DocumentsContract.buildDocumentUri(EXTERNAL_STORAGE_AUTHORITY, CANDIDATES[0])
            }.getOrNull()
            if (start != null) {
                runCatching { putExtra(DocumentsContract.EXTRA_INITIAL_URI, start) }
            }
        }
        try {
            pickFolder.launch(intent)
        } catch (e: Exception) {
            toast("No folder picker on this phone: ${e.message}")
        }
    }

    // ------------------------------------------------------------------ listing

    private fun refresh() {
        list.removeAllViews()
        val uri = treeUri
        if (uri == null) {
            status.text = getString(R.string.direct_no_folder)
            btnCopyNew.visibility = View.INVISIBLE
            return
        }

        val root = DocumentFile.fromTreeUri(this, uri)
        if (root == null || !root.isDirectory) {
            status.text = getString(R.string.direct_denied)
            btnCopyNew.visibility = View.INVISIBLE
            return
        }
        if (!root.canRead()) {
            status.text = getString(R.string.direct_denied)
            btnCopyNew.visibility = View.INVISIBLE
            return
        }

        status.text = getString(R.string.direct_folder, root.name ?: uri.lastPathSegment ?: "?")

        val fonts = root.listFiles()
            .filter { it.isFile && it.name?.endsWith(".ttf", ignoreCase = true) == true }
            .sortedByDescending { it.lastModified() }

        if (fonts.isEmpty()) {
            status.append("\n\n" + getString(R.string.direct_empty))
            btnCopyNew.visibility = View.INVISIBLE
            return
        }

        btnCopyNew.visibility = if (root.canWrite()) View.VISIBLE else View.INVISIBLE

        if (autoInstall) {
            autoInstall = false
            // The font the user downloaded in Hi Theme is the newest file here.
            fonts.firstOrNull()?.let { writeFont(it) }
            return
        }

        list.addView(caption(getString(R.string.direct_pick)))
        val format = SimpleDateFormat("dd MMM HH:mm", Locale.US)
        for (font in fonts) {
            val kb = (font.length() / 1024).coerceAtLeast(1)
            val whenText = if (font.lastModified() > 0) format.format(Date(font.lastModified())) else ""
            val button = MaterialButton(
                this, null,
                com.google.android.material.R.attr.materialButtonOutlinedStyle
            ).apply {
                text = "${font.name}\n$kb KB  ·  $whenText"
                isAllCaps = false
                textSize = 13f
                gravity = android.view.Gravity.START or android.view.Gravity.CENTER_VERTICAL
                setPadding(28, 24, 28, 24)
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { bottomMargin = 12 }
                setOnClickListener { confirmReplace(font) }
            }
            list.addView(button)
        }
    }

    private fun caption(text: String) = TextView(this).apply {
        this.text = text
        textSize = 13f
        setTextColor(0xFF4A4F5C.toInt())
        setPadding(0, 8, 0, 16)
    }

    // -------------------------------------------------------------- write / undo

    private fun confirmReplace(target: DocumentFile) {
        val name = target.name ?: "font.ttf"
        MaterialAlertDialogBuilder(this)
            .setTitle(getString(R.string.direct_confirm_title, name))
            .setMessage(getString(R.string.direct_confirm_body, name))
            .setPositiveButton(R.string.direct_confirm_yes) { _, _ -> writeFont(target) }
            .setNegativeButton(R.string.close, null)
            .show()
    }

    private fun writeFont(target: DocumentFile) {
        val name = target.name ?: "font.ttf"
        try {
            if (!backupIfNeeded(target, name)) return

            contentResolver.openOutputStream(target.uri, "wt")?.use { out ->
                assets.open(fontAsset).use { it.copyTo(out) }
            } ?: run {
                toast(getString(R.string.direct_write_failed, "open failed"))
                return
            }

            prefs().edit()
                .putString(KEY_TARGET, target.uri.toString())
                .putString(KEY_TARGET_NAME, name)
                .apply()
            syncRestoreButton()

            val newSize = sizeKb(target.uri)
            MaterialAlertDialogBuilder(this)
                .setTitle(R.string.direct_done_title)
                .setMessage(getString(R.string.direct_done_body, name, newSize))
                .setPositiveButton(R.string.btn_open_fonts) { _, _ ->
                    if (!FontPickerHelper.open(this)) toast(getString(R.string.no_font_screen))
                }
                .setNegativeButton(R.string.close, null)
                .show()
        } catch (e: Exception) {
            MaterialAlertDialogBuilder(this)
                .setTitle(R.string.direct_write_failed_title)
                .setMessage(getString(R.string.direct_write_failed, e.message ?: e.javaClass.simpleName))
                .setPositiveButton(R.string.close, null)
                .show()
        }
    }

    /** Keeps the phone's own file safe before we overwrite it. Never backs up our own font. */
    private fun backupIfNeeded(target: DocumentFile, name: String): Boolean {
        val targetUri = target.uri.toString()
        val already = prefs().getString(KEY_TARGET, null) == targetUri &&
            prefs().getString(KEY_BACKUP, null)?.let { File(File(filesDir, "backups"), it).exists() } == true
        if (already) return true

        return try {
            val dir = File(filesDir, "backups").apply { mkdirs() }
            val backup = File(dir, name)
            contentResolver.openInputStream(target.uri)?.use { input ->
                backup.outputStream().use { output -> input.copyTo(output) }
            } ?: run {
                toast(getString(R.string.direct_write_failed, "cannot read original"))
                return false
            }
            prefs().edit().putString(KEY_BACKUP, backup.name).apply()
            true
        } catch (e: Exception) {
            toast(getString(R.string.direct_write_failed, e.message ?: "backup failed"))
            false
        }
    }

    private fun copyAsNew() {
        val uri = treeUri ?: return
        val root = DocumentFile.fromTreeUri(this, uri) ?: return
        try {
            val existing = root.findFile("HashmiNastaleeq.ttf")
            val doc = existing ?: root.createFile("font/ttf", "HashmiNastaleeq")
                ?: run {
                    toast(getString(R.string.direct_write_failed, "create failed"))
                    return
                }
            contentResolver.openOutputStream(doc.uri, "wt")?.use { out ->
                assets.open(fontAsset).use { it.copyTo(out) }
            }
            MaterialAlertDialogBuilder(this)
                .setTitle(R.string.direct_new_title)
                .setMessage(getString(R.string.direct_new_body, doc.name ?: "HashmiNastaleeq.ttf"))
                .setPositiveButton(R.string.btn_open_fonts) { _, _ ->
                    if (!FontPickerHelper.open(this)) toast(getString(R.string.no_font_screen))
                }
                .setNegativeButton(R.string.close, null)
                .show()
            refresh()
        } catch (e: Exception) {
            toast(getString(R.string.direct_write_failed, e.message ?: "copy failed"))
        }
    }

    private fun syncRestoreButton() {
        val has = prefs().getString(KEY_BACKUP, null)?.let { File(File(filesDir, "backups"), it).exists() } == true
        btnRestore.visibility = if (has) View.VISIBLE else View.GONE
    }

    private fun restoreOriginal() {
        val backupName = prefs().getString(KEY_BACKUP, null)
        val targetUri = prefs().getString(KEY_TARGET, null)
        if (backupName == null || targetUri == null) {
            toast(getString(R.string.direct_restore_none))
            return
        }
        try {
            val backup = File(File(filesDir, "backups"), backupName)
            val target = DocumentFile.fromSingleUri(this, Uri.parse(targetUri))
            if (target == null || !target.canWrite()) {
                toast(getString(R.string.direct_restore_lost))
                return
            }
            contentResolver.openOutputStream(target.uri, "wt")?.use { out ->
                backup.inputStream().use { it.copyTo(out) }
            }
            toast(getString(R.string.direct_restored))
        } catch (e: Exception) {
            toast(getString(R.string.direct_write_failed, e.message ?: "restore failed"))
        }
    }

    /** Real size on disk — DocumentFile caches its metadata, a query does not. */
    private fun sizeKb(uri: Uri): Long = try {
        contentResolver.query(
            uri,
            arrayOf(DocumentsContract.Document.COLUMN_SIZE),
            null, null, null
        )?.use { cursor ->
            if (cursor.moveToFirst() && !cursor.isNull(0)) cursor.getLong(0) / 1024 else 0L
        } ?: 0L
    } catch (e: Exception) {
        0L
    }

    private fun prefs() = getSharedPreferences(PREFS, MODE_PRIVATE)

    private fun toast(msg: String) = Toast.makeText(this, msg, Toast.LENGTH_LONG).show()
}
