# GitHub profile — خطوات بسيطة على الموقع بس (مش محتاجة كود)

الملفات بترفع البروفايل نفسه. الحاجات اللي تحت دي مفيش طريقة تتعمل من git، لازم من صفحة GitHub:

1. **الصورة الشخصية**: Settings ← Public profile ← Profile picture ← ارفع الصورة اللي عايزها تتحول لبيكسلات في البروفايل.
2. **البيو**: نفس الصفحة، Bio اكتب: `Full-stack developer · websites & Discord bots · Shadow Labs`
   و Website اكتب: `https://shadow-labs-web.vercel.app/`
   و Location اكتب: `Giza, Egypt`
3. **تثبيت المشاريع**: افتح بروفايلك ← Customize your pins ← اختار 6:
   `shadow-labs-web` (لو اترفع كـ repo)، `midterm-schedule`، `campus-dashboard`، `omar-dev`، `cyberguard-portfolio`، `donia-portfolio`.
4. **لو الصورة اتغيرت**: بعد ما تحط صورة جديدة، شغّل `python scripts/build_assets.py assets/portrait.png` من داخل الفولدر و ارفع الـ SVGs تاني.

ملاحظة: صفحة `campus-dashboard-alpha.vercel.app` بترجع DEPLOYMENT_NOT_FOUND، فمش مربوطة كـ live demo في الـ README لحد ما تعمل redeploy.
