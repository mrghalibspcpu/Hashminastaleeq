package com.hashmi.nastaleeq

import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.DocumentsContract
import android.view.Gravity
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.FileProvider
import androidx.documentfile.provider.DocumentFile
import com.google.android.material.button.MaterialButton
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import java.io.File
import java.io.FileOutputStream

/**
 * Puts Hashmi Nastaleeq where the phone's own font screen looks — without root
 * and without a second app.
 *
 * Two rules learned the hard way from real phones:
 *  1. Never touch a font the user already has (their “Milkota” is Jameel Noori).
 *     We add our own file next to it and leave everything else alone.
 *  2. The folder is not always `fonts/en` — different builds use different
 *     language folders, so we search whatever the user grants and show every
 *     folder that actually holds fonts.
 */
class DirectInstallActivity : AppCompatActivity() {

    private companion object {
        const val PREFS = "direct_install"
        const val KEY_TREE = "tree_uri"
        const val KEY_BACKUP = "backup_file"
        const val KEY_TARGET = "target_uri"
        const val KEY_LAST_DIR = "last_dir_uri"
        const val KEY_TARGET_NAME = "target_name"
        const val FONT_NAME = "HashmiNastaleeq.ttf"
        const val MAX_DEPTH = 5
        const val MAX_LISTED = 400
        const val EXTERNAL_STORAGE_AUTHORITY = "com.android.externalstorage.documents"

        // Where the Transsion (Infinix/Tecno/itel) font engine keeps its fonts.
        // Widest first — we search inside whatever the user picks.
        val THEME_APPS = listOf(
            "com.transsion.magicfont",
            "com.transsion.hithemes",
            "com.transsion.theme",
            "com.transsion.font",
            "com.android.thememanager"
        )

        val CANDIDATES = listOf(
            "primary:Android/data/com.transsion.magicfont/files/MagicFonts",
            "primary:Android/data/com.transsion.magicfont/files",
            "primary:Android/data/com.transsion.magicfont",
            "primary:MagicFonts",
            "primary:Android/data/com.transsion.hithemes/files"
        )
    }

    private val fontAsset = "fonts/HashmiNastaleeq-Regular.ttf"

    private class Folder(val path: String, val dir: DocumentFile, val fonts: List<DocumentFile>)

    private lateinit var status: TextView
    private lateinit var list: LinearLayout
    private lateinit var btnReport: MaterialButton
    private lateinit var btnRestore: MaterialButton
    private var treeUri: Uri? = null
    private var autoInstall = false
    private val folders = mutableListOf<Folder>()

    private val pickFolder =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
            val uri = result.data?.data ?: return@registerForActivityResult
            try {
                contentResolver.takePersistableUriPermission(
                    uri,
                    Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
                )
            } catch (_: Exception) {
                // read-only grant — writing then fails with a clear message
            }
            treeUri = uri
            prefs().edit().putString(KEY_TREE, uri.toString()).apply()
            autoInstall = true
            scan()
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_direct)

        status = findViewById(R.id.directStatus)
        list = findViewById(R.id.directList)
        btnReport = findViewById(R.id.btnReport)
        btnRestore = findViewById(R.id.btnRestore)

        findViewById<TextView>(R.id.directPath).text = CANDIDATES[0].removePrefix("primary:")

        findViewById<MaterialButton>(R.id.btnPick).setOnClickListener { chooseFolder() }
        findViewById<MaterialButton>(R.id.btnTheme).setOnClickListener {
            if (!FontPickerHelper.open(this)) toast(getString(R.string.no_font_screen))
        }
        btnReport.setOnClickListener { shareReport() }
        findViewById<MaterialButton>(R.id.btnThemeFont).setOnClickListener { openWithThemeApp() }
        btnRestore.setOnClickListener { restoreOriginal() }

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
        scan()

        // First run: go straight to the picker, already pointed at MagicFonts.
        if (treeUri == null) chooseFolder()
    }

    private fun chooseFolder() {
        val intent = Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).apply {
            addFlags(
                Intent.FLAG_GRANT_READ_URI_PERMISSION or
                    Intent.FLAG_GRANT_WRITE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION or
                    Intent.FLAG_GRANT_PREFIX_URI_PERMISSION
            )
            val start = treeUri ?: runCatching {
                DocumentsContract.buildDocumentUri(EXTERNAL_STORAGE_AUTHORITY, CANDIDATES[0])
            }.getOrNull()
            if (start != null) runCatching { putExtra(DocumentsContract.EXTRA_INITIAL_URI, start) }
        }
        try {
            pickFolder.launch(intent)
        } catch (e: Exception) {
            toast("No folder picker on this phone: ${e.message}")
        }
    }

    // ------------------------------------------------------------------- search

    private fun scan() {
        list.removeAllViews()
        folders.clear()
        btnReport.visibility = View.GONE

        val uri = treeUri
        if (uri == null) {
            status.text = getString(R.string.direct_no_folder)
            return
        }
        val root = DocumentFile.fromTreeUri(this, uri)
        if (root == null || !root.isDirectory || !root.canRead()) {
            status.text = getString(R.string.direct_denied)
            return
        }

        status.text = getString(R.string.direct_folder, root.name ?: uri.lastPathSegment ?: "?")
        walk(root, "", 0, HashMap())
        btnReport.visibility = View.VISIBLE

        if (folders.isEmpty()) {
            status.append("\n\n" + getString(R.string.direct_empty))
            // No fonts yet — maybe the engine has never written here. Build the
            // folder tree it expects and drop our file in.
            list.addView(MaterialButton(this).apply {
                text = getString(R.string.direct_create)
                isAllCaps = false
                textSize = 13f
                setOnClickListener { createTree(root) }
            })
            return
        }

        list.addView(caption(getString(R.string.direct_pick)))

        for (folder in folders.sortedByDescending { it.fonts.size }) {
            list.addView(folderTitle(folder))

            for (font in folder.fonts.sortedByDescending { it.lastModified() }) {
                list.addView(fontLine(font))
            }

            list.addView(MaterialButton(this, null, com.google.android.material.R.attr.materialButtonOutlinedStyle).apply {
                text = getString(R.string.direct_add_here)
                isAllCaps = false
                textSize = 13f
                gravity = Gravity.START or Gravity.CENTER_VERTICAL
                setPadding(28, 24, 28, 24)
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { bottomMargin = 14; topMargin = 4 }
                setOnClickListener { addNew(folder.dir) }
            })

            list.addView(MaterialButton(this, null, android.R.attr.borderlessButtonStyle).apply {
                text = getString(R.string.direct_replace_hint)
                isAllCaps = false
                textSize = 12f
                gravity = Gravity.START or Gravity.CENTER_VERTICAL
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { bottomMargin = 10 }
                setOnClickListener { offerReplace(folder) }
            })
        }

        if (autoInstall) {
            autoInstall = false
            // Our own file is new — nothing is overwritten, so this is safe to do.
            folders.maxByOrNull { it.fonts.size }?.let { addNew(it.dir) }
        }
    }

    /**
     * Creates MagicFonts/download/fonts/en under whatever folder was granted and
     * writes the font there. This is the shot a phone gets when nobody ever
     * downloaded a font, so the folder does not exist yet.
     */
    private fun createTree(root: DocumentFile) {
        val name = root.name?.lowercase().orEmpty()
        val path = when {
            name == "android" || name == "data" ->
                listOf("com.transsion.magicfont", "files", "MagicFonts", "download", "fonts", "en")
            name == "files" ->
                listOf("MagicFonts", "download", "fonts", "en")
            name == "magicfonts" ->
                listOf("download", "fonts", "en")
            name == "fonts" ->
                listOf("en")
            name == "en" -> emptyList()
            // Other brands keep their own layout; the safe move there is to put
            // the file straight into the folder the user picked.
            else -> if (transsion()) listOf("MagicFonts", "download", "fonts", "en") else emptyList()
        }
        try {
            var dir = root
            for (part in path) {
                dir = dir.findFile(part) ?: dir.createDirectory(part) ?: run {
                    toast(getString(R.string.direct_create_failed, part))
                    return
                }
            }
            addNew(dir)
            scan()
        } catch (e: Exception) {
            toast(getString(R.string.direct_create_failed, e.message ?: "error"))
        }
    }

    /**
     * Last idea worth trying without root: hand the .ttf to the phone's own theme
     * app and let it import it. Some builds accept a font this way, some do not —
     * the app says so instead of pretending.
     */
    private fun openWithThemeApp() {
        val uri = try {
            sharedFontUri()
        } catch (e: Exception) {
            toast("Font share failed: ${e.message}")
            return
        }
        var opened = false
        for (pkg in THEME_APPS) {
            val view = Intent(Intent.ACTION_VIEW).apply {
                setDataAndType(uri, "font/ttf")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                setPackage(pkg)
            }
            if (view.resolveActivity(packageManager) != null) {
                startActivity(view)
                opened = true
                break
            }
            val send = Intent(Intent.ACTION_SEND).apply {
                type = "font/ttf"
                putExtra(Intent.EXTRA_STREAM, uri)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                setPackage(pkg)
            }
            if (send.resolveActivity(packageManager) != null) {
                startActivity(send)
                opened = true
                break
            }
        }
        if (!opened) toast(getString(R.string.direct_theme_no))
    }

    private fun sharedFontUri() = FileProvider.getUriForFile(
        this, "$packageName.files", File(cacheDir, "share").apply { mkdirs() }.let { dir ->
            File(dir, "HashmiNastaleeq-Regular.ttf").also { file ->
                if (!file.exists()) {
                    FileOutputStream(file).use { out -> assets.open(fontAsset).use { it.copyTo(out) } }
                }
            }
        }
    )

    private fun transsion(): Boolean = listOf(
        "com.transsion.magicfont", "com.transsion.hithemes", "com.transsion.theme", "com.transsion.font"
    ).any {
        try {
            packageManager.getPackageInfo(it, 0)
            true
        } catch (e: Exception) {
            false
        }
    }

    /** DocumentFile has no tree walk, and the trees here are small. */
    private fun walk(
        dir: DocumentFile,
        path: String,
        depth: Int,
        seen: HashMap<String, MutableList<DocumentFile>>
    ) {
        if (depth > MAX_DEPTH) return
        val children = try {
            dir.listFiles()
        } catch (e: Exception) {
            return
        }
        val fonts = children.filter {
            it.isFile && it.name?.endsWith(".ttf", ignoreCase = true) == true
        }
        if (fonts.isNotEmpty()) {
            val label = if (path.isEmpty()) (dir.name ?: "fonts") else path
            folders.add(Folder(label, dir, fonts))
            seen[label] = fonts.toMutableList()
        }
        if (seen.size > 40) return
        for (child in children) {
            if (child.isDirectory && seen.size <= 40) {
                val name = child.name ?: continue
                if (name.startsWith(".")) continue
                walk(child, if (path.isEmpty()) name else "$path/$name", depth + 1, seen)
            }
        }
    }

    private fun folderTitle(folder: Folder) = TextView(this).apply {
        text = getString(R.string.direct_folder_line, folder.path, folder.fonts.size)
        textSize = 13f
        setTypeface(typeface, android.graphics.Typeface.BOLD)
        setTextColor(0xFF16181F.toInt())
        setPadding(0, 14, 0, 6)
    }

    private fun fontLine(font: DocumentFile) = TextView(this).apply {
        val kb = (font.length() / 1024).coerceAtLeast(1)
        text = "· ${font.name}  ($kb KB)"
        textSize = 12f
        setTextColor(0xFF4A4F5C.toInt())
        setPadding(0, 2, 0, 4)
    }

    private fun caption(text: String) = TextView(this).apply {
        this.text = text
        textSize = 13f
        setTextColor(0xFF4A4F5C.toInt())
        setPadding(0, 8, 0, 8)
    }

    // -------------------------------------------------------------------- write

    /** Adds our own .ttf next to the existing fonts. Never overwrites theirs. */
    private fun addNew(dir: DocumentFile) {
        try {
            val existing = dir.findFile(FONT_NAME)
            val target = existing ?: dir.createFile("font/ttf", FONT_NAME.removeSuffix(".ttf"))
            if (target == null) {
                toast(getString(R.string.direct_write_failed, "could not create the file"))
                return
            }
            contentResolver.openOutputStream(target.uri, "wt")?.use { out ->
                assets.open(fontAsset).use { it.copyTo(out) }
            } ?: run {
                toast(getString(R.string.direct_write_failed, "open failed"))
                return
            }
            prefs().edit().putString(KEY_LAST_DIR, dir.uri.toString()).apply()

            MaterialAlertDialogBuilder(this)
                .setTitle(R.string.direct_added_title)
                .setMessage(getString(R.string.direct_added_body, sizeKb(target.uri)))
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

    /** Last resort, only if “add” never shows up: swap one font, with a backup. */
    private fun offerReplace(folder: Folder) {
        val names = folder.fonts.map { it.name ?: "?" }.toTypedArray()
        MaterialAlertDialogBuilder(this)
            .setTitle(R.string.direct_confirm_title)
            .setItems(names) { _, which -> confirmReplace(folder.fonts[which]) }
            .setNegativeButton(R.string.close, null)
            .show()
    }

    private fun confirmReplace(target: DocumentFile) {
        val name = target.name ?: "font.ttf"
        MaterialAlertDialogBuilder(this)
            .setTitle(getString(R.string.direct_replace_title, name))
            .setMessage(getString(R.string.direct_confirm_body, name))
            .setPositiveButton(R.string.direct_confirm_yes) { _, _ -> writeFont(target) }
            .setNegativeButton(R.string.direct_confirm_no) { _, _ -> offerAddInstead(target) }
            .show()
    }

    private fun offerAddInstead(target: DocumentFile) {
        target.parentFile?.let { addNew(it) }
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

            MaterialAlertDialogBuilder(this)
                .setTitle(R.string.direct_done_title)
                .setMessage(getString(R.string.direct_done_body, name, sizeKb(target.uri)))
                .setPositiveButton(R.string.btn_open_fonts) { _, _ ->
                    if (!FontPickerHelper.open(this)) toast(getString(R.string.no_font_screen))
                }
                .setNegativeButton(R.string.close, null)
                .show()
            scan()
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

    // ------------------------------------------------------------------ restore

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

    // ------------------------------------------------------------------- report

    /** If the folders on this phone are unusual, this is what we need to see. */
    private fun shareReport() {
        val root = treeUri?.let { DocumentFile.fromTreeUri(this, it) } ?: return
        val sb = StringBuilder()
        sb.appendLine("Hashmi Nastaleeq — folder report")
        sb.appendLine("Device: ${Build.MANUFACTURER} ${Build.MODEL}")
        sb.appendLine("Android ${Build.VERSION.RELEASE} (SDK ${Build.VERSION.SDK_INT})")
        sb.appendLine("Picked: ${root.name}")
        sb.appendLine("App ${getString(R.string.version_line)}")
        sb.appendLine()
        var count = 0
        fun dump(dir: DocumentFile, path: String, depth: Int) {
            if (depth > MAX_DEPTH || count > MAX_LISTED) return
            val children = try {
                dir.listFiles()
            } catch (e: Exception) {
                sb.appendLine("$path/  <not readable>")
                return
            }
            for (child in children.sortedBy { it.name }) {
                if (count++ > MAX_LISTED) return
                val name = child.name ?: "?"
                when {
                    child.isDirectory -> {
                        sb.appendLine("$path/$name/")
                        dump(child, "$path/$name", depth + 1)
                    }
                    else -> sb.appendLine("$path/$name  ${child.length()} B")
                }
            }
        }
        dump(root, root.name ?: "", 0)

        try {
            val file = File(cacheDir, "hashmi-folder-report.txt")
            FileOutputStream(file).use { it.write(sb.toString().toByteArray()) }
            val uri = FileProvider.getUriForFile(this, "$packageName.files", file)
            val share = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_STREAM, uri)
                putExtra(Intent.EXTRA_SUBJECT, "Hashmi Nastaleeq — folder report")
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            startActivity(Intent.createChooser(share, getString(R.string.direct_report)))
        } catch (e: Exception) {
            toast("Report failed: ${e.message}")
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
