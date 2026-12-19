# Hashmi Nastaleeq — Android app

Ek chhoti native app (Kotlin, Material 3) jo Urdu text ko **Hashmi Nastaleeq**
mein dikhati hai, font file export/share karti hai, aur rooted phone par system
Urdu font replace karne ke liye **Magisk module** bana deti hai.

**Version 1.12** — poora interface **English** aur saaf sections; naya screen
**“Installed font packages”** jo batata hai ke phone ki font list kin packages se
banti hai (read-only) aur report share kar sakta hai.

**Version 1.11** — direct install ab **brand-neutral** (har brand ka folder,
file seedha usi mein) aur app Android ke **share sheet** mein aati hai: kisi bhi
app mein text select → Share → Hashmi Nastaleeq → nastaliq tasveer.

**Version 1.10** — agar granted folder khaali ho to app khud
`MagicFonts/download/fonts/en` bana kar font wahan rakhti hai, aur ek button
phone ke theme app mein font import karne ki koshish karta hai.

**Version 1.9** — **“Share your text as image”**: Urdu likhein, tasveer (PNG) ban
kar WhatsApp/Instagram par share ya gallery mein save — **har phone par chalti
hai**, font engine ho ya na ho, root ho ya na ho. Rooted phones par module ab
**ek tap** mein install hota hai (Magisk / KernelSU / APatch) aur reboot ka
option aata hai.

**Version 1.8** — **“Check what this phone can do”**: app probe karti hai ke is
phone par kaun sa rasta maujood hai (font folder / store / installer / root) aur
seedha ek verdict deti hai — stock Android par wohi sach kehta hai ke baghair
root system font nahi badalta.

**Version 1.7** — app sirf **apni file add** karti hai (Milkota/Jameel Noori ko
chhooti nahi), koi naya store download nahi chahiye, aur folder ke andar tak
khud search karti hai (har woh folder dikhati hai jahan .ttf hain). “Share folder
report” se phone ka asli structure bhi bhej sakte hain. Icon: **ہاشمی**.

**Version 1.6** — **ek app, koi doosri app nahi**: Infinix / Tecno / itel par app
khud phone ke font folder (SAF) mein font likh deti hai — zFont ko jo kaam
**zFile / Shizuku** ke baghair nahi hota, woh yahan seedha ho jata hai. Folder
picker khud khulta hai (already us folder par), aur naya font file khud likh
diya jata hai. Naya launcher icon bhi (apne hi font ke ح se bana).

**Version 1.5** — ek hi bara button: **“Apply on this phone”**. Font save hota hai
aur seedha phone par maujood font-installer (zFont) ko chala jata hai, package par
aim kiya hua (chooser nahi). Installer na ho to wohi tap folder route khol deta
hai. Purane saare raste “Agar one tap se kaam na bane” ke neeche chale gaye hain.

**Version 1.4 ki khaas cheez** — **“Direct apply — no zFont”**: Infinix / Tecno / itel par app
khud font phone ke apne font folder mein likh deti hai (SAF se), phir **My fonts**
usay laga deta hai. Na root, na zFont — aur asli file ka backup bhi rehta hai.
Iske ilawa “Add to phone fonts (no root)” + **“Send to zFont”** handover bhi
mojood hain.

**Download (sideload):**
https://github.com/mrghalibspcpu/Hashminastaleeq/releases/download/android-latest/HashmiNastaleeq.apk

APK GitHub Actions se banti hai — har change par nayi build release
[`android-latest`](https://github.com/mrghalibspcpu/Hashminastaleeq/releases/tag/android-latest)
mein aa jati hai (workflow: `.github/workflows/android.yml`).

## App kya karti hai

| Screen | Kaam |
|---|---|
| Home (sab se upar) | **“Apply on this phone”** — ek tap: phone ka font folder ho to wahan seedha likhna, warna zFont handover, warna font list |
| Home | apna Urdu text Hashmi Nastaleeq mein likhein/dekhein, size slider, 3 sample buttons |
| Home → **Share your text as image** | Urdu text Hashmi Nastaleeq mein PNG — White/Cream/Dark, share ya gallery mein save |
| Home → Export | `.ttf` ko **Downloads** mein save, ya `Share` se kisi bhi app (Canva, Word, WhatsApp) ko bhejna |
| Home → **Advanced: direct apply** | Infinix/Tecno/itel: phone ka font folder chun kar us mein font likh deti hai (asli file ka backup, “Restore” se wapas) — phir My fonts apply karta hai |
| Home → **Add to phone fonts (no root)** | font ko Downloads mein save karta hai, steps dikhata hai, aur seedha phone ke font screen par le jata hai |
| Home → Set up system font | root check, `Magisk module` banana (rooted), aur baghair root per-brand hidayat |

## System font: sach kya hai

Android system fonts `/system/fonts` (read-only partition) mein hote hain. **Koi
bhi app — yeh, zFont, koi bhi — baghair root system font nahi badal sakti.**
Isi liye:

- **Rooted phone (Magisk):** app ek module zip banati hai jo
  `NotoNastaliqUrdu-Regular.ttf` ko Hashmi Nastaleeq se replace karta hai.
  Magisk → Modules → Install from storage → reboot. Poore phone par Urdu isi
  font mein dikhta hai. Uninstall: module hatayein + reboot.
- **Bina root, installer app (zFont waghera):** “Send to zFont” se file installer
  ko chali jati hai; wahan *My Fonts → Import* se apply — wohi tareeqa jo pehle
  kisi font ke sath chala tha.
- **Bina root, Infinix / Tecno / itel (Hi Theme / MagicFonts):** phone apne
  download kiye fonts `Android/data/com.transsion.magicfont/files/MagicFonts/download/fonts/en`
  mein rakhta hai. “Direct apply” us folder ko SAF se khol kar aap ke download
  kiye font ki jagah Hashmi Nastaleeq likh deti hai, phir **My fonts → Apply**.
  Yeh wohi trick hai jo zFont Infinix par lagata hai — magar seedha iss app se.
- **Bina root, magar phone ka apna font picker maujood ho** (Infinix / Tecno /
  itel “My Fonts”, Xiaomi Themes → Fonts, Realme / Oppo / Vivo Display → Font):
  app font ko Downloads mein save karke seedha us screen par le jati hai — wahan
  “+” tile se file chun kar apply kar dein. Yeh wohi tareeqa hai jo zFont
  istemal karta hai (jahan font “Milkota” jaisi entry ban jata hai).
- **Bina root aur stock Android (Pixel / Android One):** koi font picker nahi
  hota, is liye system-wide change mumkin nahi — app preview/export/share deti
  hai.

Ye limitation Android ki hai, app ki nahi.

## Khud build karna

```bash
cd android
gradle assembleDebug          # APK: app/build/outputs/apk/debug/app-debug.apk
```

Zaroorat: **JDK 17**, Android SDK (platform 34, build-tools), Gradle 8.7.
Android Studio mein folder khol kar Run bhi kar sakte hain.

## Structure

```
android/
├── app/src/main/java/com/hashmi/nastaleeq/
│   ├── MainActivity.kt         preview, export, share
│   ├── DirectInstallActivity.kt Infinix/Tecno: font folder (SAF) mein likhna, backup, restore
│   └── InstallActivity.kt      root check, Magisk module, instructions
├── app/src/main/assets/fonts/HashmiNastaleeq-Regular.ttf
├── app/src/main/res/        layouts, strings, theme, icon
└── app/build.gradle.kts
```

Licence: font **SIL OFL 1.1** (`../OFL.txt`), app code **MIT** (`../LICENSE`).
Typeface by **Syed Sakhir Hashmi**.
