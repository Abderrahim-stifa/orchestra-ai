# ORCHESTRA AI

<p align="center"><img src="assets/orchestra-ai-icon.svg" alt="ORCHESTRA AI app icon" width="180"/></p>


**Copyright © 2026 Abderrahim Stifa (@Abderrahim-stifa). All rights reserved.**  
تفاصيل الملكية وحقوق الاستخدام: [COPYRIGHT.md](COPYRIGHT.md) · [LICENSE](LICENSE).

منصة عربية لتنسيق موارد الذكاء الاصطناعي وفق مبدأ المجاني أولاً.

## التشغيل

Backend:
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

ثم افتح http://localhost:3000، وواجهة API على http://localhost:8000/docs.

## طبيعة البرنامج وحجمه

ORCHESTRA AI هو **تطبيق واجهة وتنسيق (Orchestration UI)**؛ لا يحتوي على نموذج ذكاء اصطناعي خاص به ولا يُعد بديلاً عن نماذج مثل ChatGPT أو Claude أو Gemini. دوره هو استقبال طلب المستخدم، وإدارة الاتصال بالمزوّدين أو النماذج المحلية التي يربطها المستخدم، ثم عرض النتائج وتنظيمها.

حجم مثبّت Windows في البناء الحالي يقارب **20 MB**:
- مثبّت EXE: نحو 19.5 MB.
- مثبّت MSI: نحو 20.8 MB.

هذه أحجام ملفات التثبيت، ولا تشمل أحجام النماذج المحلية أو البرامج الخارجية مثل Ollama؛ فهذه تُثبّت أو تُحمّل بشكل منفصل عند الحاجة.

## تطبيق Windows

أضيفت بنية تطبيق سطح مكتب باستخدام Tauri 2، مع واجهة Next.js ثابتة وخادم Python مرفق كعملية محلية. عند تشغيل التطبيق يُحفظ ملف قاعدة البيانات في مجلد بيانات المستخدم، ويبدأ الخادم على جهازه فقط (127.0.0.1).

يُبنى مثبّت Windows تلقائياً بواسطة [Windows desktop workflow](.github/workflows/windows-desktop.yml). بعد نجاح تشغيل Workflow، يمكن تنزيل ملفات NSIS وMSI من قسم Artifacts في صفحة Actions. لا تُعد هذه الملفات إصداراً منشوراً أو مختبراً على جميع الأجهزة حتى الآن.

## تجربة الإعداد المبسّط (نسخة أولية)

- يفحص التطبيق تلقائياً وجود Ollama على الجهاز المحلي.
- إذا كان Ollama يعمل وتوجد نماذج محمّلة، يمكن ربط أول نموذج بنقرة واحدة دون API Key.
- لا ينزّل التطبيق نموذجاً كبيراً في الخلفية ولا يرسل بيانات إلى خدمة خارجية دون موافقة المستخدم.
- إذا لم يكن Ollama مثبتاً، تظهر وصلة إلى صفحة التنزيل الرسمية. التثبيت التلقائي وتطبيق Windows مستقل ما زالا ضمن مراحل التطوير؛ النسخة الحالية تتطلب تشغيل Backend وFrontend كما هو موضح أعلاه.
- لا تتوفر حالياً خدمة سحابية مجانية مجهولة الهوية ومضمونة بلا إعداد؛ إضافة مزود سحابي تتطلب حساباً ومفتاحاً وفق شروطه.

## ملاحظات

- لا تُعتبر الحصة متاحة إلا إذا وردت من مصدر رسمي أو أدخلها المستخدم.
- لا ينشئ النظام حسابات آلية ولا يتجاوز قيود المزوّدين.
- يلزم تفعيل موافقة المستخدم قبل إرسال أي بيانات إلى مزوّد خارجي.
- هذا MVP تجريبي: قبل الإنتاج يجب تشفير الأسرار، استخدام PostgreSQL، إضافة مصادقة، وإدارة مهام خلفية ومراقبة.

## لقطات الواجهة الحقيقية

تُلتقط صور فعلية من التطبيق عند كل تحديث للكود على الفرع `main` بواسطة GitHub Actions (نسخة سطح المكتب والهاتف)، ثم تُحدّث الملفات داخل مجلد `screenshots/`.

<p align="center">
  <strong>واجهة سطح المكتب</strong><br/>
  <img src="screenshots/dashboard-desktop.png" alt="لقطة حقيقية لواجهة ORCHESTRA AI على الحاسوب" width="900"/>
</p>

<p align="center">
  <strong>واجهة الهاتف</strong><br/>
  <img src="screenshots/dashboard-mobile.png" alt="لقطة حقيقية لواجهة ORCHESTRA AI على الهاتف" width="360"/>
</p>

<p align="center">الصور ناتجة عن تشغيل التطبيق واختبار الواجهة في Chromium، وليست تصاميم تخيلية.</p>

---

<p align="center">
  <strong>© 2026 Abderrahim Stifa (@Abderrahim-stifa) — جميع الحقوق محفوظة.</strong><br/>
  <a href="COPYRIGHT.md">إشعار حقوق الملكية</a> · <a href="LICENSE">شروط الاستخدام</a>
</p>
