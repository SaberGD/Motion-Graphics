إنت شغال على جهازي (Mac Apple Silicon). الفولدر ده `saber-ads` فيه إعلانين 3D جاهزين لـ Saber Group ومحتاجين رندر ومونتاج نهائي بس. رد عليا بالمصري، والمواعيد بتوقيت القاهرة.

**اقرا الأول:** `blender/KNOWLEDGE_BASE.md` و`blender/ad_number/SCRIPT.md`.

**المطلوب بالترتيب:**
1. اتأكد إن Blender **5.2.6 LTS** موجود في `/Applications/Blender.app`. لو مش موجود قولي أنزله من blender.org، أو استأذني تنزله إنت. اتأكد كمان من `ffmpeg` و`python3`.
2. من جوه الفولدر شغّل الاختبار:
   `bash blender/render_all.sh check`
   لازم يطلع سطر فيه `GPU METAL` وآخره `CHECK OK`. افتح الصور في `out/check/final` و`out/check/banner` وبص عليها.
3. قيس السرعة قبل الرندر الكامل: شغّل كام فريم بالجودة النهائية، وقولي الوقت المتوقع:
   `/Applications/Blender.app/Contents/MacOS/Blender -b --python blender/ad_number/film.py -- --shot C --frames 100-102 --samples 48 --scale 150 --gpu 1 --out out/speed`
   لو الإجمالي أكتر من ساعتين، اقترح عليا `SAMPLES=24` أو `SCALE=100`.
4. الرندر الكامل في الخلفية، ومع `caffeinate` عشان الجهاز ماينامش:
   `caffeinate -i bash blender/render_all.sh`
   لو وقف لأي سبب، شغّل نفس الأمر تاني وهيكمّل من مكانه.
5. راجع النتيجة قبل ما تسلّمني: `out/not_a_number_ad.mp4` (حوالي 20 ثانية) و`out/banner_ad.mp4` (8 ثواني)، الاتنين 1080x1920 و30fps. طلّع فريمات من كل مشهد وبص على: نص عربي مقلوب أو مقصوص، إيد أو رجل داخلة في الجسم، وميض بين الفريمات، والكلام ماشي مع الكروت.

**ممنوع من غير ما تسألني:** تغيير السكريبت أو التصميم أو الكلام، إعادة تسجيل الصوت (متسجل خلاص في `blender/ad_number/vo/`، و`vo.py` بيستهلك رصيد)، أو نشر أي حاجة.

**للعلم:**
- الرندر اتجرّب على Linux بالـ CPU بس، والـ Metal لسه أول مرة. لو طلع خطأ GPU قولي، ومؤقتًا `GPU=0` بيشتغل على الـ CPU.
- «يوسف» اسم تخيلي، وشهادة الإعلان تصميم تخيلي. لو عندي التصميم الحقيقي هديهولك مكان `blender/ad_number/tex/cert.png` بنفس المقاس (1400x1000).
