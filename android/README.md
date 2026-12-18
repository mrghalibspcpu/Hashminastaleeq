# Hashmi Nastaleeq — Android app

Ek chhoti native app (Kotlin, Material 3) jo Urdu text ko **Hashmi Nastaleeq**
mein dikhati hai, font file export/share karti hai, aur rooted phone par system
Urdu font replace karne ke liye **Magisk module** bana deti hai.

**Download (sideload):**
https://github.com/mrghalibspcpu/Hashminastaleeq/releases/download/android-latest/HashmiNastaleeq.apk

APK GitHub Actions se banti hai — har change par nayi build release
[`android-latest`](https://github.com/mrghalibspcpu/Hashminastaleeq/releases/tag/android-latest)
mein aa jati hai (workflow: `.github/workflows/android.yml`).

## App kya karti hai

| Screen | Kaam |
|---|---|
| Home | apna Urdu text Hashmi Nastaleeq mein likhein/dekhein, size slider, 3 sample buttons |
| Home → Export | `.ttf` ko **Downloads** mein save, ya `Share` se kisi bhi app (Canva, Word, WhatsApp) ko bhejna |
| Home → Set up system font | root check, `Magisk module` banana (rooted), aur baghair root per-brand hidayat |

## System font: sach kya hai

Android system fonts `/system/fonts` (read-only partition) mein hote hain. **Koi
bhi app — yeh, zFont, koi bhi — baghair root system font nahi badal sakti.**
Isi liye:

- **Rooted phone (Magisk):** app ek module zip banati hai jo
  `NotoNastaliqUrdu-Regular.ttf` ko Hashmi Nastaleeq se replace karta hai.
  Magisk → Modules → Install from storage → reboot. Poore phone par Urdu isi
  font mein dikhta hai. Uninstall: module hatayein + reboot.
- **Bina root:** app preview, export, share deti hai; aur Samsung / Xiaomi /
  Realme / Oppo / Vivo ke apne font stores ke steps dikhati hai (jahan woh
  allow karte hain).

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
│   ├── MainActivity.kt      preview, export, share
│   └── InstallActivity.kt   root check, Magisk module, instructions
├── app/src/main/assets/fonts/HashmiNastaleeq-Regular.ttf
├── app/src/main/res/        layouts, strings, theme, icon
└── app/build.gradle.kts
```

Licence: font **SIL OFL 1.1** (`../OFL.txt`), app code **MIT** (`../LICENSE`).
Typeface by **Syed Sakhir Hashmi**.
