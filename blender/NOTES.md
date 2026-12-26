# مذكرة تعلّم Blender

ملخص اللي اتعلمته من سلسلتين Crossmind Studio:
[Introduction to Blender](https://www.youtube.com/playlist?list=PLgO2ChD7acqH5S3fCO1GbAJC55NeVaCCp) و
[Animated Character Creation](https://www.youtube.com/playlist?list=PLgO2ChD7acqFl3vtixa673FwCf2OfcCqK).
السلسلة الأولى متسجلة على Blender 2.81 والتانية على 3.4، والتطبيقات هنا على **Blender 5.2 LTS** عن طريق Python.

## اليوم 1: الأساسيات
- `G` حركة، `R` دوران، `S` حجم. بعدها `X/Y/Z` لتثبيت المحور، ونفس الحرف مرتين = المحور المحلي (Local).
- `Alt+G/R/S` يرجّع التحويل للصفر. `Ctrl+A` يطبّقه (Apply) فيبقى الـ scale = 1.
- `Shift+D` نسخ، `Ctrl+J` دمج، `P` فصل، `/` عزل الأوبجكت.
- أي أوبجكت جديد بيظهر مكان الـ **3D Cursor**. `Shift+S` يوديه للمركز أو للتحديد.
- الـ **Origin** هو نقطة الدوران: باب بيلف من المفصلة = origin على الحرف.
- الـ Pivot أربع حالات: Bounding Box / 3D Cursor / Individual Origins / Active Element.
- Snapping: `Ctrl` أثناء الحركة. Vertex للمحاذاة الدقيقة، وFace مع Align Rotation للزق على سطح.
- الكاميرا: `Ctrl+Alt+0` تاخد زاوية الـ viewport، و`N > View > Lock Camera to View` للتحريك من جواها.

## اليوم 2: Edit Mode
- `1/2/3` = نقط / حواف / أوجه. `Alt+Click` = loop كامل. `L` = كل المتصل. `Ctrl +/-` يكبّر أو يصغّر التحديد.
- `E` extrude، `I` inset، `Ctrl+R` loop cut، `Ctrl+B` bevel، `K` knife، `V` rip، و`Ctrl+Click` extrude لمكان الماوس.
- Bridge Edge Loops يوصل حلقتين، Grid Fill يقفل فتحة بمربعات (**لازم عدد حواف زوجي**)، Spin للمواسير والمقابض.
- `O` = Proportional Editing (تحديد ناعم). Connected Only يمنع التأثير على الأجزاء المنفصلة.
- **قاعدة الـ Subdivision:** الحواف البعيدة بتنعم، والحافتين القريبين بيعملوا زاوية حادة. الحدة = المسافة بين الـ support loops.

## اليوم 3: Modifiers
- الفكرة: تعديل غير مدمّر، يتغيّر ويتحرّك في أي وقت. الترتيب من فوق لتحت مهم.
- Array (مع Object Offset على Empty للدوائر والأبراج)، Boolean (أداة القص تتعرض Bounds)، Bevel، Mirror، Solidify.
- Screw = سن مسمار، ونفسه بزاوية 360 = مخرطة (لمبة، كوباية، قطع شطرنج).
- Simple Deform: Twist / Bend / Taper / Stretch. Displace مع texture للصخور والأسطح العضوية.
- **Vertex Groups** بتحدد فين الـ modifier يشتغل، وVertex Weight Proximity بيخلّيها تتغير بقرب أوبجكت تاني (ممتاز للموشن جرافيك).

## اليوم 4: الخامات
- أي خامة = Shader (الفيزياء) + Texture (التفاصيل) + UV (مكان التفاصيل).
- اشتغل بمقاسات قريبة من الحقيقة؛ الـ subsurface والعدسة والإضاءة معتمدين عليها.
- Metallic يا 0 يا 1. Roughness هو أهم رقم للواقعية: **مفيش سطح نضيف** — حط noise أو smudges على الـ Roughness.
- شوكولاتة وجبنة وجلد = لازم Subsurface. زجاج = Transmission + IOR 1.45.
- صور الـ Roughness وNormal لازم **Non-Color**.
- الأرض المبلولة = Mix Shader بين البلاط ومية (roughness ≈ 0) وماسك noise بـ contrast عالي.
- Color Ramp / Map Range هما اللي بيتحكموا في أي texture.

## اليوم 5: الإضاءة
- مباشر + غير مباشر (GI). الضوء بيرتد **ومعاه لون السطح**.
- 4 مصادر: HDRI، لمبات (Point/Sun/Spot/Area)، Emission، ولوحات استوديو.
- مصدر أكبر = ظل أنعم. الـ Sun يهمه الدوران بس، والـ Point يهمه المكان بس.
- Ray Visibility: لمبة تنوّر من غير ما تبان في الانعكاس (اقفل Glossy)، أو لوحة ما تبانش للكاميرا.
- وصفة: HDRI ضعيف للـ fill + key دافي + rim بارد + accent صغير للتفصيلة المهمة.

## Topology
- Quads قدر الإمكان، والحواف تمشي مع شكل الجسم والعضلات. كثافة أعلى **عند المفاصل بس**.
- مثلثين جنب بعض = مربع. الـ N-gon يتحل بقطع Knife يوصل بين الأركان.
- عايز تفاصيل زيادة في منطقة من غير ما تكمّل اللوب في الموديل كله: Inset وامسح جنب واسحب.
- الـ poles (نقطة عليها 5 حواف أو أكتر) تتحط في مكان مسطح مش بيتني.
- لما توصّل جزئين لازم عدد النقط يتساوى (إيد 10 ودراع 20: قلّل أو زوّد قبل الدمج).

## الشخصية: الأطراف
- الكتف حلقة دايرية، extrude للدراع، وبعدين loops بالتدريج: ابدأ بدقة قليلة وزوّد وقت الحاجة.
- الكوع والركبة: bevel للّوب الأوسط وبعدين تضييق، وبروز بسيط للعضمة.
- الكف: مقطع 5 فوق و5 تحت، extrude، وبعدين صباع واحد يتعمل صح ويتنسخ 3 مرات بمقاسات مختلفة.
- الرجل مش خط مستقيم: الفخد لقدام شوية، والسمانة لورا.
- العين: كورة جوه للقزحية (مقعّرة) وكورة شفافة برّه (محدّبة)، وده اللي بيدي اللمعة.
