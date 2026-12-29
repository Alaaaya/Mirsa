مرسى 3.6.1 — تحديث patch لـ «مرسى AI» فوق 3.6.

**الثيمات الفاتحة الجديدة في «مرسى AI» (PR #7):**
- 3 ثيمات فاتحة متدرّجة: «سماوي وخوخي» (`sunrise`)، «نعناعي وبحري» (`seafoam`)، «بنفسجي ومرجاني» (`lavender`).
- هيدر زجاجي عائم (floating glass header) وشريط الثيمات.

**صلاحيات المالك على السيرفر + قفل Face ID إضافي:**
- واجهة إدارة المالك تظهر فقط بعد ما يؤكّد السيرفر الدور (`role: "owner"` + `canAccessAdmin: true`) — `canShowAdminUI` و`canRunTools` ما بيصيروا `true` غير بعد تحقق السيرفر، وأي رد `401`/`403` بينزّل الدور فوراً.
- قفل `Face ID` إضافي بعد تحقق السيرفر قبل فتح لوحة المالك.
- الباك-إند موجود بالمستودع تحت `backend/mirsa-ai-relay/` (Python stdlib فقط، مع 9 اختبارات end-to-end) — **لازم ينشر على السيرفر ويُنضبط `MIRSA_AI_OWNER_ACCOUNT_ID`** حتى تشتغل صلاحيات المالك (fail-closed: إذا مش مضبوطين ما حدا مالك).
- المستخدم العادي يشوف بس الرسالة والرد وقائمة الثيمات — بدون أزرار إعدادات أو سجل أو فصل اتصال.

**ملاحظة تحقق صريحة:** الـ IPA مبني من كوميت الدمج `e7f44d91bdc5641dd13702a163d3cb5d0bd7431c` عبر تشغيل CI ناجح 19/19 (mode=private-device، `https://github.com/Alaaaya/Mirsa-iOS/actions/runs/51979441232`). رقم الإصدار الداخلي في `Info.plist` لسا `3.6` (`8.544.73`) — يعني اسم الإصدار 3.6.1 بس الرقم الداخلي ما انرفع. الـ IPA **غير موقّع للتنصيب الذاتي**، ووضع `private-device` يتخطّى اختبارات المحاكي والواجهة. مؤكد داخل الثنائي: `ForgeChatLightThemes`، `sunrise`، `seafoam`، `lavender`، `MirsaAIOwnerAdmin`، `canShowAdminUI`.

SHA-256: `e603fb08383f17d8fbfd9edc284df0e69f7785b26134239ef32cb4d630ec89f4`

---

Mirsa 3.6.1 — a patch update for Mirsa AI on top of 3.6.

**New light themes in Mirsa AI (PR #7):**
- 3 light gradient themes: sunrise (سماوي وخوخي), seafoam (نعناعي وبحري), and lavender (بنفسجي ومرجاني).
- Floating glass header with the theme bar.

**Server-enforced owner controls + extra Face ID gate:**
- The owner admin UI appears only after the server confirms the role (`role: "owner"` + `canAccessAdmin: true`) — `canShowAdminUI` and `canRunTools` stay `false` until then, and any `401`/`403` drops the role immediately.
- An additional Face ID lock after server verification before opening the owner panel.
- The backend lives in the repo at `backend/mirsa-ai-relay/` (Python stdlib only, with 9 end-to-end tests) — **it must be deployed to the server and `MIRSA_AI_OWNER_ACCOUNT_ID` set** for owner controls to work (fail-closed: nobody is owner when these are unset).
- Regular users see only the message, the reply, and the theme list — no settings, log, or disconnect buttons.

**Honest verification note:** this IPA was built from merge commit `e7f44d91bdc5641dd13702a163d3cb5d0bd7431c` by a green 19/19 CI run (mode=private-device, `https://github.com/Alaaaya/Mirsa-iOS/actions/runs/51979441232`). The internal `Info.plist` version string is still `3.6` (`8.544.73`) — the release is named 3.6.1, the internal number was not bumped. The IPA is **unsigned and not self-installable**, and private-device mode skips simulator and UI tests. Confirmed in the binary: `ForgeChatLightThemes`, `sunrise`, `seafoam`, `lavender`, `MirsaAIOwnerAdmin`, `canShowAdminUI`.

SHA-256: `e603fb08383f17d8fbfd9edc284df0e69f7785b26134239ef32cb4d630ec89f4`
