# EYE DETECT AI

Ko'z tubi rasmi orqali diabetik retinopatiya (DR) skriningi: telefon rasmni oladi, backend uni
baholaydi (ICDR 0–4) va ilova svetofor natijasini ko'rsatadi (🔴 yo'naltirish / 🟢 yo'q / ⚪ baholab
bo'lmadi). Qo'shimcha: tashqi ko'z tahlili, ko'z mashqlari, Pomodoro va 20-20-20 eslatmasi.

> Bu skrining vositasi, tashxis emas. DR modeli loyihaning o'z aniqlik talabidan hali o'tmagan;
> har bir natijani oftalmolog tasdiqlaydi.

| Papka | Nima | Batafsil |
|---|---|---|
| `composeApp/` | Android ilova: Kotlin Multiplatform + Jetpack Compose, CameraX, Ktor, Room + SQLCipher, WorkManager, MediaPipe, TFLite | shu fayl |
| `backend/` | FastAPI backend, Vercel'da: Claude vision (xom HTTP, SDK'siz), Vercel Blob, Postgres | [backend/README.md](backend/README.md), [Android integratsiya qo'llanmasi](backend/docs/ANDROID_INTEGRATION.md) |
| `training/` | DR va teri modellarini o'qitish/baholash (alohida CUDA venv) | [training/README.md](training/README.md) |

## Ilova imkoniyatlari

- **DR skriningi:** bemor ID + ko'z → kamera yoki galereya → server natijasi (qaror, referable DR
  ehtimoli, ICDR daraja). REFER bo'lsa "oftalmolog topish" tugmasi; natijani ulashish.
- **Oflayn:** internet yo'q bo'lsa rasm navbatga qo'yiladi va keyin avtomatik yuboriladi. Qurilmadagi
  TFLite modeli faqat REFER'ni ko'rsatadi; yashil NO_REFER hech qachon oflayn ko'rsatilmaydi.
- **Tarix:** qurilmada, shifrlangan (SQLCipher) bazada.
- **Boshqa tahlillar:** tur tanlash ekrani faqat serverda modeli tayyor (`model_ready`) turlarni
  ko'rsatadi. Hozir production'da faqat tashqi ko'z (Claude, aniqligi baholanmagan).
- **Ko'z mashqlari:** nuqtani kuzatish, yaqin-uzoq fokus, pilpirash + palming; 20-20-20 eslatmasi va
  Pomodoro fonda (WorkManager) ishlaydi.
- Til: o'zbek (asosiy), rus, ingliz.

## Ishga tushirish

1. Android Studio'da repo ildizini oching (Gradle wrapper bor).
2. Repo ildizida `local.properties` (git'ga kirmaydi):
   ```properties
   API_KEY=<backend egasi alohida beradi>
   # debug build: lokal backend (bo'lmasa emulyator uchun http://10.0.2.2:8000/)
   API_BASE_URL=http://<kompyuter-LAN-IP>:8000/
   # release build: faqat HTTPS
   RELEASE_API_URL=https://eye-detect-backend.vercel.app/
   ```
   URL `/` bilan tugashi shart. Cleartext `http://` faqat debug'da ruxsat
   (`composeApp/src/debug/res/xml/network_security_config.xml`); release build HTTPS bo'lmasa yoki
   kalit placeholder bo'lsa qurilmaydi.
3. Sync + Run. Emulyatorda kamera cheklangan — galereyadan tanlang.

## Tekshirish

```bash
./gradlew :composeApp:testDebugUnitTest   # unit testlar (Robolectric, sdk=34)
./gradlew :composeApp:assembleDebug       # debug APK
```

Backend testlari va lokal ishga tushirish: [backend/README.md](backend/README.md).
