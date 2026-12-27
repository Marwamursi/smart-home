"""Server-side translation of everything the engines say (English -> Arabic / Turkish).

The engines keep producing English; `translate()` walks a result and swaps every known
sentence. Fixed sentences are looked up in TR, sentences with numbers/names use PATTERNS.
Anything unknown (e.g. text the user typed) is returned unchanged.
"""
import re

LANGS = ("en", "ar", "tr")
_IDX = {"ar": 0, "tr": 1}
MAX_SENTENCE = 3000  # nothing we produce is longer; keeps the patterns away from huge inputs
SKIP_KEYS = {"status", "category", "group", "item"}  # codes / user-typed text, never translated

# English -> (Arabic, Turkish)
TR = {
    # ---- appliances and types -------------------------------------------------------------
    "Washing machine": ("غسالة الملابس", "Çamaşır makinesi"),
    "Refrigerator": ("الثلاجة", "Buzdolabı"),
    "Oven": ("الفرن", "Fırın"),
    "Wardrobe": ("خزانة الملابس", "Gardırop"),
    "Plants": ("النباتات", "Bitkiler"),
    "Front-load": ("تحميل أمامي", "Önden yüklemeli"),
    "Add the Prewash option (if your model has it).": ("أضف خيار الغسيل المسبق Prewash (إن وُجد في موديلك).", "Ön yıkama (Prewash) seçeneğini ekleyin (modelinizde varsa)."),
    "Add the Prewash or Intensive option (if your model has it).": ("أضف خيار Prewash أو Intensive (إن وُجد في موديلك).", "Prewash veya Intensive seçeneğini ekleyin (modelinizde varsa)."),
    "Alt ısıtma (bottom heat)": ("Alt ısıtma (تسخين سفلي)", "Alt ısıtma (alt ısıtma)"),
    "Alt-üst ısıtma (static: top + bottom)": ("Alt-üst ısıtma (ثابت: علوي + سفلي)", "Alt-üst ısıtma (statik: üst + alt)"),
    "Alt-üst ısıtma, then Izgara (grill) for the last 3 min": ("Alt-üst ısıtma ثم Izgara (شواية) لآخر 3 دقائق", "Alt-üst ısıtma, son 3 dakika Izgara"),
    "Arçelik / Beko / Vestel oven": ("فرن أرتشيليك / بيكو / فستل", "Arçelik / Beko / Vestel fırın"),
    "Arçelik / Beko / Vestel oven: if you use Fanlı (fan) mode instead, lower the temperature by 20°C and check 10% earlier.": ("فرن أرتشيليك / بيكو / فستل: إذا استخدمت وضع Fanlı (المروحة) خفّض الحرارة 20°م وتفقّد الطعام قبل 10% من الوقت.", "Arçelik / Beko / Vestel fırın: Fanlı (fan) modunu kullanırsanız sıcaklığı 20°C düşürün ve %10 erken kontrol edin."),
    "Bosch / Siemens front-load": ("بوش / سيمنز تحميل أمامي", "Bosch / Siemens önden yüklemeli"),
    "Bosch / Siemens oven": ("فرن بوش / سيمنز", "Bosch / Siemens fırın"),
    "Bosch / Siemens oven: if you use 4D Hot Air, lower the temperature by 20°C and check 10% earlier.": ("فرن بوش / سيمنز: إذا استخدمت 4D Hot Air خفّض الحرارة 20°م وتفقّد الطعام قبل 10% من الوقت.", "Bosch / Siemens fırın: 4D Hot Air kullanırsanız sıcaklığı 20°C düşürün ve %10 erken kontrol edin."),
    "Bosch / Siemens: program names can differ slightly by model year, so check the names on your panel.": ("بوش / سيمنز: أسماء البرامج قد تختلف قليلاً حسب سنة الموديل، فراجع الأسماء في لوحة غسالتك.", "Bosch / Siemens: program adları model yılına göre biraz değişebilir, panelinizdeki adları kontrol edin."),
    "Combi steam (steam + hot air)": ("Combi steam (بخار + هواء ساخن)", "Combi steam (buhar + sıcak hava)"),
    "Conventional": ("تقليدي (Conventional)", "Geleneksel (Conventional)"),
    "Conventional (top + bottom heat, generic)": ("تقليدي (تسخين علوي وسفلي، عام)", "Geleneksel (üst + alt ısıtma, genel)"),
    "Cottons": ("قطن (Cottons)", "Pamuklu (Cottons)"),
    "Delicates/Silk": ("ملابس رقيقة/حرير (Delicates/Silk)", "Hassas/İpek (Delicates/Silk)"),
    "LG front-load": ("إل جي تحميل أمامي", "LG önden yüklemeli"),
    "LG: the Steam / TurboWash options are not needed for normal loads. Program names can differ by model.": ("إل جي: خيارات Steam / TurboWash غير ضرورية للحمولات العادية. أسماء البرامج قد تختلف حسب الموديل.", "LG: normal yükler için Steam / TurboWash seçenekleri gerekmez. Program adları modele göre değişebilir."),
    "Lower the spin speed to 400-600 rpm for delicate items.": ("للهدوم الرقيقة قلّلي سرعة العصر إلى 400-600 دورة/دقيقة.", "Hassas parçalar için sıkma hızını 400-600 devire düşürün."),
    "Pizza / Bottom heat": ("Pizza / تسخين سفلي", "Pizza / Alt ısıtma"),
    "Pizza setting (or Bottom heat)": ("وضع البيتزا Pizza (أو التسخين السفلي)", "Pizza ayarı (veya Alt ısıtma)"),
    "Preheat fully before putting the food in.": ("سخّن الفرن جيداً قبل إدخال الطعام.", "Yemeği koymadan önce fırını iyice ön ısıtın."),
    "Samsung front-load": ("سامسونج تحميل أمامي", "Samsung önden yüklemeli"),
    "Samsung oven": ("فرن سامسونج", "Samsung fırın"),
    "Samsung oven: if you use Convection (fan) mode, lower the temperature by 20°C and check 10% earlier.": ("فرن سامسونج: إذا استخدمت وضع Convection (المروحة) خفّض الحرارة 20°م وتفقّد الطعام قبل 10% من الوقت.", "Samsung fırın: Convection (fan) modunu kullanırsanız sıcaklığı 20°C düşürün ve %10 erken kontrol edin."),
    "Samsung: for everyday loads the Eco Bubble option washes well even in cold water. Program names can differ by model.": ("سامسونج: للحمولات اليومية خيار Eco Bubble يغسل جيداً حتى بالماء البارد. أسماء البرامج قد تختلف حسب الموديل.", "Samsung: günlük yüklerde Eco Bubble seçeneği soğuk suda bile iyi yıkar. Program adları modele göre değişebilir."),
    "Steam / combi-steam oven": ("فرن بخار / بخار مدمج", "Buharlı / kombi buharlı fırın"),
    "Steam keeps food moist: use the Combi Steam mode for meat, fish and bread, and plain Hot Air for crisp roast potatoes.": ("البخار يحافظ على رطوبة الطعام: استخدم Combi Steam للحم والسمك والخبز، وHot Air العادي للبطاطس المقرمشة.", "Buhar yemeği nemli tutar: et, balık ve ekmek için Combi Steam, çıtır patates için normal Hot Air kullanın."),
    "Top/bottom heat": ("Top/bottom heat (تسخين علوي وسفلي)", "Top/bottom heat (üst/alt ısıtma)"),
    "Top/bottom heat, then Grill for the last 3 min": ("Top/bottom heat ثم Grill لآخر 3 دقائق", "Top/bottom heat, son 3 dakika Grill"),
    "Conventional, then Grill for the last 3 min": ("Conventional ثم Grill لآخر 3 دقائق", "Conventional, son 3 dakika Grill"),
    "Whirlpool / Electrolux / Indesit front-load": ("ويرلبول / إلكترولوكس / إنديزيت تحميل أمامي", "Whirlpool / Electrolux / Indesit önden yüklemeli"),
    "Whirlpool / Electrolux / Indesit: program names can differ by model, so check your panel.": ("ويرلبول / إلكترولوكس / إنديزيت: أسماء البرامج قد تختلف حسب الموديل، فراجع لوحة غسالتك.", "Whirlpool / Electrolux / Indesit: program adları modele göre değişebilir, panelinizi kontrol edin."),
    "Wool / Handwash": ("صوف / غسيل يدوي (Wool / Handwash)", "Yünlü / El yıkama (Wool / Handwash)"),
    "Synthetics": ("ألياف صناعية (Synthetics)", "Sentetik (Synthetics)"),
    "Easy Care": ("عناية سهلة (Easy Care)", "Kolay Ütü (Easy Care)"),
    "Synthetics / Easy care": ("ألياف صناعية / عناية سهلة", "Sentetik / Kolay bakım"),
    "Easy-Care": ("عناية سهلة (Easy-Care)", "Kolay bakım (Easy-Care)"),
    "Front-load (generic)": ("تحميل أمامي (عام)", "Önden yüklemeli (genel)"),
    "Arçelik / Beko front-load with dials (Pamuklu, Sentetik, Narin, Yünlü)": (
        "أرتشيليك / بيكو تحميل أمامي بالمقابض (Pamuklu, Sentetik, Narin, Yünlü)",
        "Arçelik / Beko önden yüklemeli, düğmeli (Pamuklu, Sentetik, Narin, Yünlü)"),
    "Pamuklu (Cotton)": ("Pamuklu (قطن)", "Pamuklu (Pamuk)"),
    "Sentetik (Synthetics)": ("Sentetik (ألياف صناعية)", "Sentetik"),
    "Narin (Delicates)": ("Narin (ملابس رقيقة)", "Narin (Hassas)"),
    "Yünlü (Wool)": ("Yünlü (صوف)", "Yünlü"),
    "automatic (use the Sıkma Yok button to skip the spin)": (
        "تلقائي (اضغط زر Sıkma Yok لإلغاء العصر)", "otomatik (sıkmayı atlamak için Sıkma Yok düğmesi)"),
    "Press the Ön Yıkama (pre-wash) button.": (
        "اضغط زر Ön Yıkama (غسيل مسبق).", "Ön Yıkama (ön yıkama) düğmesine basın."),
    "Press the Sıkma Yok (no spin) button for very delicate items.": (
        "للملابس الرقيقة جداً اضغط زر Sıkma Yok (بدون عصر).",
        "Çok hassas parçalar için Sıkma Yok (sıkmasız) düğmesine basın."),
    "Arçelik 5 kg dial machine: turn the left knob to the program and the right knob to the temperature (Isıtma Yok = cold). Do not load more than 5 kg. Elde Yıkama = hand wash, Durulama = rinse only, Sıkma+Pompa = spin and drain only.": (
        "غسالة أرتشيليك 5 كجم بالمقابض: أدر المقبض الأيسر على البرنامج والأيمن على الحرارة (Isıtma Yok = بدون تسخين). لا تحمّل أكثر من 5 كجم. Elde Yıkama = غسيل يدوي، Durulama = شطف فقط، Sıkma+Pompa = عصر وتفريغ فقط.",
        "Arçelik 5 kg düğmeli makine: soldaki düğmeyi programa, sağdakini sıcaklığa çevirin (Isıtma Yok = soğuk). 5 kg'dan fazla yüklemeyin. Elde Yıkama = el yıkama, Durulama = sadece durulama, Sıkma+Pompa = sadece sıkma ve boşaltma."),
    "Top-load (agitator)": ("تحميل علوي (بمحرّك تحريك)", "Üstten yüklemeli (karıştırıcılı)"),
    "Top-load (impeller / no agitator)": ("تحميل علوي (دوّار / بدون محرّك تحريك)", "Üstten yüklemeli (çarklı / karıştırıcısız)"),
    "Semi-automatic (twin tub)": ("نصف أوتوماتيك (حوضان)", "Yarı otomatik (çift kazanlı)"),
    "Washer-dryer combo": ("غسالة ونشّافة في جهاز واحد", "Kurutmalı çamaşır makinesi"),
    "Single door": ("باب واحد", "Tek kapılı"),
    "Double door (top freezer)": ("بابان (الفريزر في الأعلى)", "Çift kapılı (üstte dondurucu)"),
    "Double door (bottom freezer)": ("بابان (الفريزر في الأسفل)", "Çift kapılı (altta dondurucu)"),
    "Side-by-side": ("بابان متجاوران (Side-by-side)", "Yan yana (Side-by-side)"),
    "French door": ("أبواب فرنسية (French door)", "Fransız kapılı (French door)"),
    "Mini fridge": ("ثلاجة صغيرة", "Mini buzdolabı"),
    "Conventional (top + bottom heat)": ("تقليدي (تسخين علوي وسفلي)", "Geleneksel (üst + alt ısıtma)"),
    "Fan / convection": ("مروحة / حمل حراري", "Fanlı / konveksiyon"),
    "Gas oven": ("فرن غاز", "Gazlı fırın"),
    "Microwave combo": ("فرن ميكروويف مدمج", "Mikrodalga kombi"),
    "Air-fryer oven": ("فرن بقلاية هوائية", "Airfryer fırın"),
    "Toaster oven": ("فرن توستر", "Mini fırın (tost makinesi)"),
    "Daily outfit": ("إطلالة يومية", "Günlük kombin"),
    "Formal / events": ("رسمي / مناسبات", "Resmi / davetler"),
    "Sport": ("رياضة", "Spor"),
    "Indoor": ("داخلي", "İç mekan"),
    "Outdoor / garden": ("خارجي / حديقة", "Dış mekan / bahçe"),
    "Succulent / cactus": ("عصاريات / صبّار", "Sukulent / kaktüs"),

    # ---- form labels and options ----------------------------------------------------------
    "Main fabric": ("القماش الرئيسي", "Ana kumaş"),
    "How dirty?": ("ما مدى اتساخها؟", "Ne kadar kirli?"),
    "Cotton / linen": ("قطن / كتان", "Pamuk / keten"),
    "Towels": ("مناشف", "Havlular"),
    "Synthetic / mixed": ("صناعي / مخلوط", "Sentetik / karışık"),
    "Sportswear": ("ملابس رياضية", "Spor giyim"),
    "Denim / jeans": ("جينز", "Kot / jean"),
    "Wool": ("صوف", "Yün"),
    "Silk / delicates": ("حرير / أقمشة رقيقة", "İpek / hassas kumaşlar"),
    "Lightly worn": ("لُبست قليلاً", "Hafif kullanılmış"),
    "Heavily soiled": ("شديدة الاتساخ", "Çok kirli"),
    "Ingredients (comma separated, optional if you upload a photo)":
        ("المكوّنات (مفصولة بفواصل، اختياري إذا رفعت صورة)", "Malzemeler (virgülle ayırın, fotoğraf yüklüyorsanız isteğe bağlı)"),
    "What are you cooking? (comma separated, optional if you upload a photo)":
        ("ماذا ستطبخ؟ (مفصولة بفواصل، اختياري إذا رفعت صورة)", "Ne pişiriyorsunuz? (virgülle ayırın, fotoğraf yüklüyorsanız isteğe bağlı)"),
    "Weight in kg (optional, for meat and chicken)":
        ("الوزن بالكيلوغرام (اختياري، للحم والدجاج)", "Kilogram cinsinden ağırlık (isteğe bağlı, et ve tavuk için)"),
    "Your clothes (comma separated, e.g. white shirt, black jeans, sneakers)":
        ("ملابسك (مفصولة بفواصل، مثال: قميص ابيض، جينز ازرق، كوتشي)", "Giysileriniz (virgülle ayırın, örn: beyaz gömlek, siyah kot, spor ayakkabı)"),
    "Temperature in °C": ("درجة الحرارة بالمئوية °C", "Sıcaklık (°C)"),
    "Rain?": ("هل تمطر؟", "Yağmur var mı?"),
    "No": ("لا", "Hayır"),
    "Yes": ("نعم", "Evet"),
    "Plant name (optional if you upload a photo)": ("اسم النبتة (اختياري إذا رفعت صورة)", "Bitki adı (fotoğraf yüklüyorsanız isteğe bağlı)"),
    "Soil right now (touch it)": ("حالة التربة الآن (المسها)", "Şu anki toprak durumu (dokunun)"),
    "Dry": ("جافة", "Kuru"),
    "Slightly moist": ("رطبة قليلاً", "Hafif nemli"),
    "Wet": ("مبلولة", "Islak"),
    "Any problem?": ("هل هناك مشكلة؟", "Herhangi bir sorun var mı?"),
    "None": ("لا يوجد", "Yok"),
    "Yellow leaves": ("اصفرار الأوراق", "Sarı yapraklar"),
    "Brown tips": ("أطراف بنية", "Kahverengi uçlar"),
    "Drooping / wilting": ("ذبول / تدلٍّ", "Sarkma / solma"),
    "Spots on leaves": ("بقع على الأوراق", "Yapraklarda lekeler"),
    "Insects / pests": ("حشرات / آفات", "Böcekler / zararlılar"),

    # ---- laundry ----------------------------------------------------------------------------
    "Whites": ("الأبيض", "Beyazlar"),
    "Colours": ("الملوّن", "Renkliler"),
    "Darks (black / grey / navy)": ("الغامق (أسود / رمادي / كحلي)", "Koyular (siyah / gri / lacivert)"),
    "Cotton": ("قطن", "Pamuklu"),
    "Synthetics / Easy-care": ("صناعي / سهل العناية", "Sentetik / Kolay ütü"),
    "Delicates": ("الأقمشة الرقيقة", "Hassas"),
    "Wool / Hand wash": ("صوف / غسيل يدوي", "Yünlü / El yıkama"),
    "Normal / Heavy duty": ("عادي / للأوساخ الشديدة", "Normal / Yoğun"),
    "Permanent Press": ("Permanent Press (سهل الكي)", "Kolay ütü (Permanent Press)"),
    "Delicates (cold)": ("الرقيقة (ماء بارد)", "Hassas (soğuk)"),
    "Normal": ("عادي", "Normal"),
    "Easy care": ("سهل العناية", "Kolay bakım"),
    "Delicate": ("رقيق", "Hassas"),
    "Delicate (cold)": ("رقيق (ماء بارد)", "Hassas (soğuk)"),
    "Wash timer 12-15 min": ("مؤقّت الغسيل 12-15 دقيقة", "Yıkama zamanlayıcı 12-15 dk"),
    "Wash timer 8-10 min": ("مؤقّت الغسيل 8-10 دقائق", "Yıkama zamanlayıcı 8-10 dk"),
    "Wash timer 4-6 min": ("مؤقّت الغسيل 4-6 دقائق", "Yıkama zamanlayıcı 4-6 dk"),
    "Wash timer 4-6 min (cold)": ("مؤقّت الغسيل 4-6 دقائق (ماء بارد)", "Yıkama zamanlayıcı 4-6 dk (soğuk)"),
    "Cold": ("بارد", "Soğuk"), "Warm": ("دافئ", "Ilık"), "Hot": ("ساخن", "Sıcak"),
    "use the spin tub": ("استخدم حوض العصر", "Sıkma kazanını kullanın"),
    "Turn items inside out and use a detergent for darks.":
        ("اقلب القطع من الداخل واستخدم منظفاً مخصصاً للألوان الغامقة.", "Giysileri ters çevirin ve koyu renkler için uygun deterjan kullanın."),
    "Wash new coloured items separately the first time: they may bleed.":
        ("اغسل القطع الملوّنة الجديدة وحدها في المرة الأولى فقد يخرج منها اللون.", "Yeni renkli giysileri ilk yıkamada ayrı yıkayın: boya salabilirler."),
    "Heavily soiled: add a pre-wash or extra rinse if your machine has it.":
        ("اتساخ شديد: أضف غسلة أولية أو شطفة إضافية إن كانت متوفرة في غسالتك.", "Çok kirli: makinenizde varsa ön yıkama veya ekstra durulama ekleyin."),
    "Wash towels on their own and skip fabric softener (it reduces absorbency).":
        ("اغسل المناشف وحدها ولا تستخدم المنعّم لأنه يقلل امتصاصها.", "Havluları tek başına yıkayın ve yumuşatıcı kullanmayın (emiciliği azaltır)."),
    "No fabric softener: it traps odours in sportswear.":
        ("بدون منعّم أقمشة: فهو يحبس الروائح في الملابس الرياضية.", "Yumuşatıcı kullanmayın: spor giysilerde kokuyu hapseder."),
    "Turn jeans inside out to protect the colour.":
        ("اقلب الجينز من الداخل للحفاظ على لونه.", "Rengini korumak için kotları ters çevirin."),
    "Use wool detergent and never tumble dry.":
        ("استخدم منظف الصوف ولا تجفّفه في النشّافة أبداً.", "Yün deterjanı kullanın, kurutma makinesine asla atmayın."),
    "Use a laundry bag and gentle detergent.":
        ("استخدم كيس غسيل ومنظفاً لطيفاً.", "Çamaşır filesi ve hafif deterjan kullanın."),
    "In wash+dry mode, load only about half the drum capacity.":
        ("في وضع الغسل والتجفيف املأ نصف سعة الأسطوانة تقريباً فقط.", "Yıkama+kurutma modunda tamburu yaklaşık yarısına kadar doldurun."),
    "The agitator is rough on fabric: put delicates in a mesh bag.":
        ("محرّك التحريك قاسٍ على الأقمشة: ضع الملابس الرقيقة في كيس شبكي.", "Karıştırıcı kumaşlara sert davranır: hassas giysileri file içine koyun."),
    "Twin tub: fill the water to the temperature shown, then move the clothes to the spin tub for 3-5 min.":
        ("حوضان: املأ الماء بالحرارة المعروضة ثم انقل الملابس إلى حوض العصر لمدة 3-5 دقائق.",
         "Çift kazanlı: suyu gösterilen sıcaklıkta doldurun, sonra çamaşırları 3-5 dk sıkma kazanına aktarın."),
    "invalid fabric or dirtiness": ("نوع القماش أو درجة الاتساخ غير صالح", "Geçersiz kumaş veya kirlilik düzeyi"),
    "Please upload a photo of the clothes.": ("يرجى رفع صورة للملابس.", "Lütfen giysilerin fotoğrafını yükleyin."),
    "could not decode image": ("تعذّرت قراءة الصورة", "Görüntü okunamadı"),
    "empty image": ("الصورة فارغة", "Görüntü boş"),
    "No ANTHROPIC_API_KEY set.": ("لم يتم ضبط مفتاح ANTHROPIC_API_KEY.", "ANTHROPIC_API_KEY ayarlanmamış."),

    # ---- fridge -----------------------------------------------------------------------------
    "Shakshuka": ("شكشوكة", "Domatesli yumurta (Shakshuka)"),
    "Omelette": ("أومليت", "Omlet"),
    "Chicken and rice": ("دجاج مع أرز", "Tavuklu pilav"),
    "Lentil soup": ("شوربة عدس", "Mercimek çorbası"),
    "Pasta with tomato sauce": ("معكرونة بصلصة الطماطم", "Domates soslu makarna"),
    "Foul medames": ("فول مدمس", "Ful medames (bakla yemeği)"),
    "Tuna sandwich": ("ساندويتش تونة", "Ton balıklı sandviç"),
    "Fresh salad": ("سلطة طازجة", "Taze salata"),
    "Okra stew (bamia)": ("مرق بامية", "Bamya yemeği"),
    "Oven potatoes": ("بطاطس بالفرن", "Fırında patates"),
    "Egg fried rice": ("أرز مقلي بالبيض", "Yumurtalı kızarmış pilav"),
    "Cheese toast": ("توست بالجبن", "Peynirli tost"),
    "Chicken soup": ("شوربة دجاج", "Tavuk çorbası"),
    "Pancakes": ("بان كيك", "Pankek"),
    "Eggplant in tomato sauce": ("باذنجان بصلصة الطماطم", "Domates soslu patlıcan"),
    "Sauté onion, add chopped tomato until saucy, make wells, crack eggs in, cover 5-7 min.":
        ("حمّر البصل، أضف الطماطم المقطعة حتى تصبح صلصة، اصنع حفراً صغيرة واكسر البيض فيها، وغطِّ 5-7 دقائق.",
         "Soğanı kavurun, doğranmış domatesi sulanana kadar pişirin, çukurlar açıp yumurtaları kırın, 5-7 dk kapağı kapalı pişirin."),
    "Whisk eggs with salt, cook in a hot oiled pan, add fillings, fold.":
        ("اخفق البيض مع الملح، اطهه في مقلاة ساخنة مدهونة بالزيت، أضف الحشوة ثم اطوِه.",
         "Yumurtaları tuzla çırpın, yağlı sıcak tavada pişirin, iç malzemeyi ekleyip katlayın."),
    "Brown chicken with onion, add rice and 2x water, simmer covered until rice is done.":
        ("حمّر الدجاج مع البصل، أضف الأرز وضعف كميته من الماء، واتركه على نار هادئة مغطى حتى ينضج الأرز.",
         "Tavuğu soğanla kavurun, pirinci ve 2 kat su ekleyin, pirinç pişene kadar kısık ateşte kapalı pişirin."),
    "Sauté onion, add rinsed lentils and water, simmer 25 min, blend, finish with lemon.":
        ("حمّر البصل، أضف العدس المغسول والماء، اتركه 25 دقيقة على نار هادئة، اخلطه بالخلاط وأضف الليمون.",
         "Soğanı kavurun, yıkanmış mercimek ve su ekleyin, 25 dk kaynatın, blenderdan geçirip limon sıkın."),
    "Boil pasta; simmer onion and tomato into a sauce; toss together.":
        ("اسلق المعكرونة، واطبخ البصل والطماطم على نار هادئة لتصبح صلصة، ثم اخلطهما معاً.",
         "Makarnayı haşlayın; soğan ve domatesi sos olana kadar pişirin; karıştırın."),
    "Warm the beans, mash lightly, top with chopped tomato, oil and lemon.":
        ("سخّن الفول، اهرسه قليلاً، وزيّنه بالطماطم المقطعة والزيت والليمون.",
         "Baklayı ısıtın, hafifçe ezin, doğranmış domates, zeytinyağı ve limonla servis edin."),
    "Mix tuna with lemon, fill bread, add vegetables.":
        ("اخلط التونة مع الليمون، واحشُ بها الخبز، وأضف الخضار.", "Tonu limonla karıştırın, ekmeğe doldurun, sebze ekleyin."),
    "Chop everything, dress with lemon, oil and salt.":
        ("قطّع كل المكونات وتبّلها بالليمون والزيت والملح.", "Her şeyi doğrayın, limon, yağ ve tuzla tatlandırın."),
    "Brown onion (and meat), add tomato and okra, simmer until tender.":
        ("حمّر البصل (واللحم)، أضف الطماطم والبامية، واتركها على نار هادئة حتى تنضج.",
         "Soğanı (ve eti) kavurun, domates ve bamyayı ekleyin, yumuşayana kadar pişirin."),
    "Cut, toss with oil and salt, roast at 200°C until golden.":
        ("قطّعها، اخلطها بالزيت والملح، واخبزها على 200°م حتى تتذهّب.",
         "Doğrayın, yağ ve tuzla karıştırın, 200°C'de altın rengi olana kadar fırınlayın."),
    "Stir-fry vegetables, add cooked rice, push aside and scramble eggs in, mix.":
        ("قلّب الخضار في المقلاة، أضف الأرز المطبوخ، أزِحه جانباً واخفق البيض فيها، ثم اخلط الجميع.",
         "Sebzeleri sote edin, pişmiş pilavı ekleyin, kenara itip yumurtaları çırpın, hepsini karıştırın."),
    "Top bread with cheese (and tomato), grill until melted.":
        ("ضع الجبن (والطماطم) على الخبز واشوِه حتى يذوب الجبن.",
         "Ekmeğin üzerine peynir (ve domates) koyup peynir eriyene kadar ızgarada pişirin."),
    "Boil chicken with onion, add chopped vegetables, simmer until tender.":
        ("اسلق الدجاج مع البصل، أضف الخضار المقطعة، واتركه على نار هادئة حتى ينضج.",
         "Tavuğu soğanla haşlayın, doğranmış sebzeleri ekleyin, yumuşayana kadar pişirin."),
    "Whisk batter, rest 10 min, cook on a lightly oiled pan.":
        ("اخفق الخليط، اتركه 10 دقائق، ثم اطهه في مقلاة مدهونة قليلاً بالزيت.",
         "Hamuru çırpın, 10 dk dinlendirin, hafif yağlı tavada pişirin."),
    "Fry eggplant slices, simmer in onion-tomato sauce.":
        ("اقلِ شرائح الباذنجان واتركها تنضج في صلصة البصل والطماطم.", "Patlıcan dilimlerini kızartın, soğanlı domates sosunda pişirin."),
    "tomato": ("طماطم", "domates"), "egg": ("بيض", "yumurta"), "onion": ("بصل", "soğan"), "garlic": ("ثوم", "sarımsak"),
    "pepper": ("فلفل", "biber"), "chicken": ("دجاج", "tavuk"), "rice": ("أرز", "pirinç"), "carrot": ("جزر", "havuç"),
    "lentils": ("عدس", "mercimek"), "potato": ("بطاطس", "patates"), "lemon": ("ليمون", "limon"), "pasta": ("معكرونة", "makarna"),
    "cheese": ("جبن", "peynir"), "beans": ("فول", "fasulye"), "tuna": ("تونة", "ton balığı"), "bread": ("خبز", "ekmek"),
    "lettuce": ("خس", "marul"), "cucumber": ("خيار", "salatalık"), "beef": ("لحم بقر", "dana eti"), "okra": ("بامية", "bamya"),
    "flour": ("دقيق", "un"), "milk": ("حليب", "süt"), "yogurt": ("زبادي", "yoğurt"), "spinach": ("سبانخ", "ıspanak"),
    "eggplant": ("باذنجان", "patlıcan"),
    "The small freezer box is for short-term freezing only; don't rely on it for long storage.":
        ("صندوق الفريزر الصغير للتجميد قصير المدى فقط، فلا تعتمد عليه للتخزين الطويل.",
         "Küçük dondurucu bölmesi yalnızca kısa süreli dondurma içindir; uzun süreli saklama için güvenmeyin."),
    "Keep raw meat and chicken on the bottom shelf so it can't drip onto other food.":
        ("ضع اللحم والدجاج النيء على الرف السفلي حتى لا يقطر على بقية الطعام.",
         "Çiğ et ve tavuğu alt rafta tutun, böylece diğer yiyeceklere damlamaz."),
    "Eye-level shelves are the easiest to see: keep leftovers and things to use soon there.":
        ("الرفوف في مستوى النظر هي الأسهل رؤيةً: ضع فيها البقايا وما يجب استهلاكه قريباً.",
         "Göz hizasındaki raflar en kolay görülür: artıkları ve yakında tüketilecekleri oraya koyun."),
    "Shelves are narrow: store tall bottles in the door and plan trays instead of big dishes.":
        ("الرفوف ضيقة: ضع الزجاجات الطويلة في الباب واستخدم صواني بدل الأطباق الكبيرة.",
         "Raflar dardır: uzun şişeleri kapıda saklayın, büyük tabaklar yerine tepsi kullanın."),
    "Use the wide shelves for platters; keep raw meat in the lowest drawer.":
        ("استخدم الرفوف العريضة للأطباق الكبيرة، وضع اللحم النيء في أسفل درج.",
         "Geniş rafları büyük tabaklar için kullanın; çiğ eti en alt çekmecede tutun."),
    "No real freezer: don't buy frozen food for this fridge, and keep it for drinks and ready-to-eat items.":
        ("لا يوجد فريزر حقيقي: لا تشترِ طعاماً مجمداً لهذه الثلاجة، واستخدمها للمشروبات والأطعمة الجاهزة.",
         "Gerçek dondurucu yok: bu buzdolabı için dondurulmuş gıda almayın; içecek ve hazır yiyecekler için kullanın."),
    "No recipe matches yet: try adding more ingredients.":
        ("لا توجد وصفة مناسبة بعد: جرّب إضافة مكوّنات أكثر.", "Henüz uygun tarif yok: daha fazla malzeme eklemeyi deneyin."),
    "Upload a photo or type your ingredients.":
        ("ارفع صورة أو اكتب مكوّناتك.", "Bir fotoğraf yükleyin veya malzemelerinizi yazın."),

    # ---- oven -------------------------------------------------------------------------------
    "fish": ("سمك", "balık"), "potatoes": ("بطاطس", "patates"), "vegetables": ("خضار", "sebze"), "cake": ("كيك", "kek"),
    "pizza": ("بيتزا", "pizza"), "lasagna": ("لازانيا", "lazanya"), "roast": ("لحم مشوي", "kızartma et"),
    "kofta": ("كفتة", "köfte"), "cookies": ("بسكويت", "kurabiye"), "sambusa": ("سمبوسة", "sambusa"),
    "Top + bottom heat": ("تسخين علوي وسفلي", "Üst + alt ısıtma"),
    "Bottom + top heat (no grill)": ("تسخين سفلي وعلوي (بدون شواية)", "Alt + üst ısıtma (ızgarasız)"),
    "Bottom + top heat": ("تسخين سفلي وعلوي", "Alt + üst ısıtma"),
    "Bottom heat dominant": ("التسخين السفلي هو الأقوى", "Alt ısıtma baskın"),
    "Top + bottom heat, grill for the last 3 min": ("تسخين علوي وسفلي، وشواية في آخر 3 دقائق", "Üst + alt ısıtma, son 3 dakika ızgara"),
    "Gas flame, tray on the middle shelf": ("لهب الغاز، والصينية على الرف الأوسط", "Gaz alevi, tepsi orta rafta"),
    "Combi / convection (not microwave-only)": ("وضع كومبي / حمل حراري (وليس ميكروويف فقط)", "Kombi / konveksiyon (yalnızca mikrodalga değil)"),
    "Air fry / bake": ("قلي هوائي / خَبز", "Hava ile kızartma / pişirme"),
    "Middle": ("الأوسط", "Orta"), "Upper-middle": ("بين الأوسط والعلوي", "Orta-üst"),
    "Lower-middle": ("بين الأوسط والسفلي", "Orta-alt"), "Lower": ("السفلي", "Alt"),
    "Cooked when the thickest part reaches 75°C (juices run clear).":
        ("ينضج عندما يبلغ أسمك جزء فيه 75°م (ويكون العصير رائقاً).", "En kalın yeri 75°C'ye ulaşınca pişmiştir (suyu berrak akar)."),
    "Cover with foil if the skin browns too fast.":
        ("غطِّه بورق الألمنيوم إذا احمرّ الجلد بسرعة.", "Derisi çok hızlı kızarırsa folyoyla örtün."),
    "Done at 63°C inside; it should flake easily with a fork.":
        ("ينضج عند 63°م من الداخل ويجب أن يتفتت بسهولة بالشوكة.", "İçi 63°C'ye ulaşınca pişer; çatalla kolayca parçalanmalı."),
    "Dry the pieces and spread them in one layer so they crisp.":
        ("جفّف القطع وافرشها في طبقة واحدة لتصبح مقرمشة.", "Parçaları kurulayıp tek kat yayın, böylece çıtır olurlar."),
    "Turn them halfway.": ("اقلبها في منتصف الوقت.", "Yarı sürede çevirin."),
    "Cut to equal sizes for even cooking.": ("قطّعها بأحجام متساوية لينضج الجميع بالتساوي.", "Eşit pişmesi için aynı boyutta doğrayın."),
    "Don't open the door in the first 20 minutes.": ("لا تفتح باب الفرن في أول 20 دقيقة.", "İlk 20 dakika fırın kapağını açmayın."),
    "Done when a skewer comes out clean.": ("تنضج عندما يخرج السيخ نظيفاً.", "Kürdan temiz çıkınca pişmiştir."),
    "Place a tray of hot water on the bottom for a crisp crust.":
        ("ضع صينية ماء ساخن في الأسفل ليصبح القشر مقرمشاً.", "Çıtır kabuk için alta sıcak su dolu bir tepsi koyun."),
    "Preheat the tray too for a crisp base.": ("سخّن الصينية أيضاً للحصول على قاعدة مقرمشة.", "Çıtır taban için tepsiyi de önceden ısıtın."),
    "Cover with foil for the first 30 minutes, then uncover to brown.":
        ("غطِّها بالألمنيوم أول 30 دقيقة ثم اكشفها لتتحمّر.", "İlk 30 dakika folyoyla kapatın, sonra kızarması için açın."),
    "Medium is 63°C inside; rest the meat 10 minutes before cutting.":
        ("التسوية المتوسطة عند 63°م من الداخل؛ اترك اللحم يستريح 10 دقائق قبل التقطيع.",
         "Orta pişmişlik içte 63°C'dir; kesmeden önce eti 10 dk dinlendirin."),
    "Cook through to 71°C inside (minced meat).": ("اطهها حتى تبلغ 71°م من الداخل (اللحم المفروم).", "İçi 71°C olana kadar pişirin (kıyma)."),
    "Leave space between them; they firm up as they cool.": ("اترك مسافة بينها؛ فهي تتماسك عند التبريد.", "Aralarında boşluk bırakın; soğudukça sertleşirler."),
    "Brush with oil or egg wash and turn once.": ("افرشها بالزيت أو البيض المخفوق واقلبها مرة واحدة.", "Yağ veya yumurta sürüp bir kez çevirin."),
    "Preheat fully; the oven's light/beep may come before the walls are hot.":
        ("سخّن الفرن جيداً؛ فقد يضيء المؤشر أو يصدر صفيراً قبل أن تسخن الجدران.", "Fırını tam ısıtın; ışık/sinyal duvarlar ısınmadan önce gelebilir."),
    "The fan cooks faster, so we lowered the temperature by 20°C.":
        ("المروحة تنضج أسرع، لذلك خفّضنا الحرارة 20°م.", "Fan daha hızlı pişirir, bu yüzden sıcaklığı 20°C düşürdük."),
    "Heat comes from the bottom: rotate the tray halfway for even browning.":
        ("الحرارة تأتي من الأسفل: أدِر الصينية في منتصف الوقت لتتحمّر بالتساوي.", "Isı alttan gelir: eşit kızarması için tepsiyi yarı sürede çevirin."),
    "Use oven-safe, non-metal dishes in combi mode unless the manual allows the metal rack.":
        ("استخدم أواني آمنة للفرن وغير معدنية في وضع كومبي ما لم يسمح الدليل بالرف المعدني.",
         "Kombi modda, kılavuz metal rafa izin vermedikçe fırına dayanıklı, metal olmayan kaplar kullanın."),
    "Don't overcrowd the basket; shake or turn halfway.":
        ("لا تكدّس السلة؛ رجّها أو اقلب الطعام في منتصف الوقت.", "Sepeti fazla doldurmayın; yarı sürede çalkalayın veya çevirin."),
    "Small ovens have hot spots near the elements: check early and turn the tray.":
        ("الأفران الصغيرة فيها بقع ساخنة قرب المقاومات: راقب مبكراً وأدِر الصينية.", "Küçük fırınlarda rezistans yakınında sıcak noktalar olur: erken kontrol edin, tepsiyi çevirin."),
    "The temperatures are too different to cook together: cook the hotter item first, then the other.":
        ("الحرارتان متباعدتان جداً للطبخ معاً: اطبخ الصنف الأعلى حرارة أولاً ثم الآخر.",
         "Sıcaklıklar birlikte pişirmek için çok farklı: önce daha sıcak olanı, sonra diğerini pişirin."),
    "Weight must be a number of kg between 0.1 and 15.": ("يجب أن يكون الوزن رقماً بالكيلوغرام بين 0.1 و15.", "Ağırlık 0,1 ile 15 kg arasında bir sayı olmalıdır."),
    "Type what you are cooking or upload a photo.": ("اكتب ما ستطبخه أو ارفع صورة.", "Ne pişirdiğinizi yazın veya fotoğraf yükleyin."),
    "No food given.": ("لم يتم إدخال طعام.", "Yiyecek girilmedi."),

    # ---- wardrobe ---------------------------------------------------------------------------
    "It's cold or rainy and you have no jacket/coat in the list: take one.":
        ("الجو بارد أو ماطر وليس في قائمتك جاكيت أو معطف: خذ واحداً معك.", "Hava soğuk veya yağmurlu ve listenizde ceket/mont yok: yanınıza bir tane alın."),
    "Nothing waterproof in this outfit: take an umbrella.": ("لا شيء مقاوم للماء في هذه الإطلالة: خذ مظلة.", "Bu kombinde su geçirmez bir şey yok: şemsiye alın."),
    "No shoes in your list.": ("لا توجد أحذية في قائمتك.", "Listenizde ayakkabı yok."),
    "Very hot: prefer light colours and loose fabrics, and drink water.":
        ("حرارة شديدة: فضّل الألوان الفاتحة والأقمشة الواسعة واشرب الماء.", "Çok sıcak: açık renkler ve bol kumaşlar tercih edin, su için."),
    "Temperature must be a number between -30 and 50 °C.": ("يجب أن تكون درجة الحرارة رقماً بين -30 و50 °م.", "Sıcaklık -30 ile 50 °C arasında bir sayı olmalıdır."),
    "Type your clothes or upload a photo.": ("اكتب ملابسك أو ارفع صورة.", "Giysilerinizi yazın veya fotoğraf yükleyin."),

    # ---- plants -----------------------------------------------------------------------------
    "aloe vera": ("ألوفيرا", "Aloe vera"), "cactus": ("صبّار", "Kaktüs"), "snake plant": ("نبات لسان الحماة", "Paşa kılıcı (yılan bitkisi)"),
    "pothos": ("بوتس", "Pothos (altın sarmaşık)"), "peace lily": ("زنبق السلام", "Barış çiçeği"), "basil": ("ريحان", "Fesleğen"),
    "mint": ("نعناع", "Nane"), "rose": ("ورد", "Gül"), "jasmine": ("ياسمين", "Yasemin"), "fern": ("سرخس", "Eğrelti otu"),
    "ficus": ("فيكس", "Kauçuk (Ficus)"), "spider plant": ("نبات العنكبوت", "Örümcek bitkisi"), "unknown plant": ("نبتة غير معروفة", "Bilinmeyen bitki"),
    "Bright light, some direct sun": ("ضوء ساطع مع بعض الشمس المباشرة", "Parlak ışık, biraz doğrudan güneş"),
    "Full sun": ("شمس كاملة", "Tam güneş"),
    "Low to bright indirect light": ("ضوء غير مباشر من خافت إلى ساطع", "Az ile parlak arası dolaylı ışık"),
    "Indirect light": ("ضوء غير مباشر", "Dolaylı ışık"),
    "Low to medium indirect light": ("ضوء غير مباشر من خافت إلى متوسط", "Az ile orta arası dolaylı ışık"),
    "6+ hours of sun": ("6 ساعات شمس أو أكثر", "6+ saat güneş"),
    "Partial shade to sun": ("من الظل الجزئي إلى الشمس", "Yarı gölge ile güneş arası"),
    "Sun to partial shade": ("من الشمس إلى الظل الجزئي", "Güneşten yarı gölgeye"),
    "Indirect light, high humidity": ("ضوء غير مباشر ورطوبة عالية", "Dolaylı ışık, yüksek nem"),
    "Bright indirect light": ("ضوء غير مباشر ساطع", "Parlak dolaylı ışık"),
    "Bright indirect light (general advice)": ("ضوء غير مباشر ساطع (نصيحة عامة)", "Parlak dolaylı ışık (genel öneri)"),
    "Water now: pour slowly until water drains from the bottom, then empty the saucer.":
        ("اسقِها الآن: صبّ الماء ببطء حتى يخرج من أسفل الأصيص، ثم أفرغ الصحن.", "Şimdi sulayın: su alttan çıkana kadar yavaşça dökün, sonra tabağı boşaltın."),
    "Don't water. Wait until the soil is completely dry.":
        ("لا تسقِها. انتظر حتى تجف التربة تماماً.", "Sulamayın. Toprak tamamen kuruyana kadar bekleyin."),
    "Don't water yet. Wait until the top 2-3 cm of soil is dry.":
        ("لا تسقِها بعد. انتظر حتى تجف 2-3 سم العلوية من التربة.", "Henüz sulamayın. Toprağın üstteki 2-3 cm'si kuruyana kadar bekleyin."),
    "Succulents prefer a deep soak followed by a long dry spell.":
        ("العصاريات تفضّل سقياً غزيراً يتبعه فترة جفاف طويلة.", "Sukulentler derin sulamadan sonra uzun bir kuru dönem sever."),
    "Water early morning or evening to reduce evaporation.":
        ("اسقِها صباحاً باكراً أو مساءً لتقليل التبخّر.", "Buharlaşmayı azaltmak için sabah erken veya akşam sulayın."),
    "Yellow leaves + wet soil: most likely overwatering or poor drainage. Let the soil dry and check the roots for rot.":
        ("اصفرار الأوراق مع تربة مبلولة: غالباً سقي زائد أو صرف ضعيف. اترك التربة تجف وافحص الجذور بحثاً عن العفن.",
         "Sarı yapraklar + ıslak toprak: büyük olasılıkla aşırı sulama veya kötü drenaj. Toprağın kurumasını bekleyin, kökleri çürüme için kontrol edin."),
    "Yellow leaves + dry soil: likely underwatering (or hungry soil). Water well and feed lightly.":
        ("اصفرار الأوراق مع تربة جافة: غالباً نقص سقي (أو تربة فقيرة). اسقِها جيداً وسمّدها بخفة.",
         "Sarı yapraklar + kuru toprak: büyük olasılıkla yetersiz sulama (veya besinsiz toprak). İyice sulayın, hafif gübreleyin."),
    "Yellow leaves: check for too little light or old leaves dropping naturally; remove the yellow ones.":
        ("اصفرار الأوراق: تحقق من قلة الضوء أو سقوط الأوراق القديمة طبيعياً؛ أزل الأوراق الصفراء.",
         "Sarı yapraklar: ışık yetersizliğini veya yaşlı yaprakların doğal dökülmesini kontrol edin; sarı yaprakları temizleyin."),
    "Brown tips usually mean dry air, salt build-up from tap water, or irregular watering. Flush the pot with water and keep a steady routine.":
        ("أطراف الأوراق البنية تعني عادةً هواءً جافاً أو تراكم أملاح من ماء الصنبور أو سقياً غير منتظم. اغسل التربة بالماء الوفير والتزم بجدول ثابت.",
         "Kahverengi uçlar genellikle kuru hava, musluk suyundan tuz birikimi veya düzensiz sulama demektir. Saksıyı bol suyla yıkayın ve düzenli bir rutin tutun."),
    "Drooping + dry soil: the plant is thirsty. Water thoroughly; it should perk up within hours.":
        ("ذبول مع تربة جافة: النبتة عطشى. اسقِها جيداً وستنتعش خلال ساعات.", "Sarkma + kuru toprak: bitki susamış. İyice sulayın; birkaç saat içinde canlanmalı."),
    "Drooping + wet soil: possible root rot. Stop watering, check the roots and repot in fresh dry soil if they are brown or mushy.":
        ("ذبول مع تربة مبلولة: احتمال تعفّن الجذور. أوقف السقي وافحص الجذور وأعد الزراعة في تربة جافة جديدة إن كانت بنية أو طرية.",
         "Sarkma + ıslak toprak: kök çürümesi olabilir. Sulamayı bırakın, kökleri kontrol edin; kahverengi veya yumuşaksa taze kuru toprağa aktarın."),
    "Drooping with moist soil: check for heat stress or too much sun and move it out of direct afternoon sun.":
        ("ذبول مع تربة رطبة: تحقق من الإجهاد الحراري أو الشمس الزائدة وانقلها بعيداً عن شمس الظهيرة المباشرة.",
         "Nemli toprakla sarkma: sıcak stresi veya fazla güneşi kontrol edin; öğleden sonra doğrudan güneşten uzaklaştırın."),
    "Leaf spots are often fungal. Remove affected leaves, water the soil (not the leaves) and improve airflow.":
        ("بقع الأوراق غالباً فطرية. أزل الأوراق المصابة، واسقِ التربة (لا الأوراق)، وحسّن التهوية.",
         "Yaprak lekeleri çoğunlukla mantar kaynaklıdır. Etkilenen yaprakları alın, toprağı (yaprakları değil) sulayın ve havalandırmayı artırın."),
    "Wipe leaves with soapy water or neem oil, isolate the plant, and repeat weekly for 3 weeks.":
        ("امسح الأوراق بماء وصابون أو زيت النيم، واعزل النبتة، وكرر أسبوعياً لمدة 3 أسابيع.",
         "Yaprakları sabunlu su veya neem yağıyla silin, bitkiyi ayırın ve 3 hafta boyunca haftalık tekrarlayın."),
    "Species not recognised: using a general schedule. Tell me the plant name for specific advice.":
        ("لم يتم التعرف على النوع: نستخدم جدولاً عاماً. أخبرني باسم النبتة للحصول على نصيحة أدق.",
         "Tür tanınmadı: genel bir program kullanılıyor. Özel öneri için bitkinin adını yazın."),
    "invalid soil or symptom": ("قيمة غير صالحة للتربة أو العَرَض", "Geçersiz toprak veya belirti değeri"),
    # ---- added recipes, ingredients, foods and plants ---------------------------------------
    "Eggplant and peanut salad (salatat aswad)": ("سلطة أسود بالدكوة", "Fıstık ezmeli patlıcan salatası"),
    "Fry or roast the eggplant, mash it, mix with peanut butter, lemon and chopped tomato.": ("اقلِ الباذنجان أو اشوِه واهرسه، ثم اخلطه بزبدة الفول السوداني والليمون والطماطم المقطعة.", "Patlıcanı kızartın veya közleyin, ezin; fıstık ezmesi, limon ve doğranmış domatesle karıştırın."),
    "Hummus": ("حمص بالطحينة", "Humus"),
    "Blend cooked chickpeas with tahini, lemon and garlic until smooth; top with oil.": ("اخلط الحمص المسلوق مع الطحينة والليمون والثوم حتى ينعم، ثم أضف الزيت على الوجه.", "Haşlanmış nohudu tahin, limon ve sarımsakla pürüzsüz olana kadar çekin; üzerine yağ gezdirin."),
    "Baba ghanoush": ("بابا غنوج", "Babagannuş"),
    "Roast the eggplant whole until soft, scoop out, mash with tahini, lemon and garlic.": ("اشوِ الباذنجان كاملاً حتى يلين، أخرج اللب واهرسه مع الطحينة والليمون والثوم.", "Patlıcanı bütün olarak yumuşayana kadar közleyin, içini alıp tahin, limon ve sarımsakla ezin."),
    "Falafel": ("فلافل (طعمية)", "Falafel"),
    "Soak dry chickpeas overnight (do not boil), grind with onion and garlic, shape and fry until brown.": ("انقع الحمص الجاف طوال الليل (دون سلق)، اطحنه مع البصل والثوم، شكّله واقلِه حتى يحمرّ.", "Kuru nohudu bir gece ıslatın (haşlamayın), soğan ve sarımsakla çekin, şekil verip kızarana kadar kızartın."),
    "Lentils and rice (mujaddara)": ("مجدّرة (عدس وأرز)", "Mercimekli pilav (mücedderre)"),
    "Fry sliced onion until dark, half-cook the lentils, add rice and water, simmer, top with the onion.": ("اقلِ شرائح البصل حتى تغمق، اسلق العدس نصف سلقة، أضف الأرز والماء واتركه على نار هادئة، ثم ضع البصل على الوجه.", "Soğan dilimlerini koyulaşana kadar kızartın, mercimeği yarı haşlayın, pirinç ve su ekleyip kısık ateşte pişirin, üzerine soğanı koyun."),
    "Menemen": ("مينيمين (بيض بالطماطم والفلفل)", "Menemen"),
    "Soften the pepper, add chopped tomato and cook down, stir in the eggs until just set.": ("ليّن الفلفل في المقلاة، أضف الطماطم المقطعة حتى تتسبك، ثم قلّب البيض حتى يتماسك.", "Biberi yumuşatın, doğranmış domatesi ekleyip suyunu çektirin, yumurtaları hafif tutana kadar karıştırın."),
    "Pasta with minced meat": ("معكرونة باللحم المفروم", "Kıymalı makarna"),
    "Brown the meat with onion, add tomato and simmer 20 min, serve over boiled pasta.": ("حمّر اللحم مع البصل، أضف الطماطم واتركه 20 دقيقة على نار هادئة، وقدّمه فوق المعكرونة المسلوقة.", "Kıymayı soğanla kavurun, domates ekleyip 20 dk kısık ateşte pişirin, haşlanmış makarnayla servis edin."),
    "Creamy mushroom pasta": ("معكرونة بالفطر والكريمة", "Kremalı mantarlı makarna"),
    "Fry the mushrooms until golden, add cream and simmer 3 min, toss with boiled pasta.": ("اقلِ الفطر حتى يتحمّر، أضف الكريمة واتركها 3 دقائق على نار هادئة، ثم اخلطها مع المعكرونة المسلوقة.", "Mantarları kızarana kadar soteleyin, krema ekleyip 3 dk pişirin, haşlanmış makarnayla karıştırın."),
    "Beef and potato stew": ("يخنة اللحم بالبطاطس", "Etli patates yemeği"),
    "Brown the beef with onion, add tomato and water, simmer 60 min, add potato for the last 25 min.": ("حمّر اللحم مع البصل، أضف الطماطم والماء واتركه 60 دقيقة على نار هادئة، وأضف البطاطس في آخر 25 دقيقة.", "Eti soğanla kavurun, domates ve su ekleyip 60 dk kısık ateşte pişirin, patatesi son 25 dk'da ekleyin."),
    "Baked fish with lemon": ("سمك بالفرن مع الليمون", "Fırında limonlu balık"),
    "Season the fish with lemon, garlic and oil, bake at 180°C for about 20 min until it flakes.": ("تبّل السمك بالليمون والثوم والزيت، واخبزه على 180°م نحو 20 دقيقة حتى يتفتت بسهولة.", "Balığı limon, sarımsak ve yağla terbiye edin, 180°C'de yaklaşık 20 dk, kolayca ayrılana kadar pişirin."),
    "Zucchini fritters": ("فطائر الكوسة", "Mücver"),
    "Grate and squeeze the zucchini, mix with egg and flour, fry spoonfuls until golden.": ("ابشر الكوسة واعصرها، اخلطها مع البيض والدقيق، واقلِها بالملعقة حتى تتحمّر.", "Kabağı rendeleyip suyunu sıkın, yumurta ve unla karıştırın, kaşıkla döküp kızartın."),
    "Mashed potatoes": ("بطاطس مهروسة", "Patates püresi"),
    "Boil the potatoes until soft, drain, mash with warm milk and butter.": ("اسلق البطاطس حتى تلين، صفّها، واهرسها مع الحليب الدافئ والزبدة.", "Patatesleri yumuşayana kadar haşlayın, süzün, ılık süt ve tereyağıyla ezin."),
    "Cucumber yogurt salad": ("سلطة الزبادي بالخيار", "Cacık"),
    "Grate or chop the cucumber, mix with yogurt, garlic and salt, serve cold.": ("ابشر الخيار أو قطّعه، اخلطه مع الزبادي والثوم والملح، وقدّمه بارداً.", "Salatalığı rendeleyin veya doğrayın, yoğurt, sarımsak ve tuzla karıştırıp soğuk servis edin."),
    "French toast": ("توست فرنسي", "Yumurtalı ekmek"),
    "Whisk egg and milk, soak the bread, fry in butter or oil until golden on both sides.": ("اخفق البيض مع الحليب، اغمس الخبز، واقلِه بالزبدة أو الزيت حتى يتحمّر من الجهتين.", "Yumurta ve sütü çırpın, ekmeği batırın, tereyağı veya yağda iki tarafını da kızartın."),
    "Rice pudding": ("أرز بالحليب", "Sütlaç"),
    "Simmer rice in milk on low heat, stirring often, until thick; add sugar at the end.": ("اطبخ الأرز في الحليب على نار هادئة مع التحريك حتى يثخن، وأضف السكر في النهاية.", "Pirinci sütte kısık ateşte sık karıştırarak koyulaşana kadar pişirin; şekeri en son ekleyin."),
    "Oatmeal": ("شوفان بالحليب", "Sütlü yulaf"),
    "Simmer oats in milk for 5 min while stirring, then add the toppings.": ("اطبخ الشوفان في الحليب 5 دقائق مع التحريك، ثم أضف الإضافات.", "Yulafı sütte karıştırarak 5 dk pişirin, sonra üzerine malzemeleri ekleyin."),
    "Banana smoothie": ("سموذي الموز", "Muzlu smoothie"),
    "Blend everything until smooth and drink it cold.": ("اخلط كل المكونات حتى تنعم واشربه بارداً.", "Hepsini pürüzsüz olana kadar çekin ve soğuk için."),
    "peanut butter": ("زبدة الفول السوداني (دكوة)", "fıstık ezmesi"),
    "chickpeas": ("حمص", "nohut"), "tahini": ("طحينة", "tahin"), "parsley": ("بقدونس", "maydanoz"),
    "mushroom": ("فطر", "mantar"), "cream": ("كريمة", "krema"), "zucchini": ("كوسة", "kabak"),
    "butter": ("زبدة", "tereyağı"), "sugar": ("سكر", "şeker"), "banana": ("موز", "muz"), "oats": ("شوفان", "yulaf"),
    "chicken pieces": ("قطع دجاج", "tavuk parçaları"), "turkey": ("ديك رومي", "hindi"),
    "cheesecake": ("تشيز كيك", "cheesecake"), "muffins": ("مافن", "muffin"), "basbousa": ("بسبوسة", "revani"),
    "baklava": ("بقلاوة", "baklava"), "borek": ("بوريك", "börek"), "moussaka": ("مسقعة", "musakka"), "pie": ("فطيرة", "tart"),
    "The centre should still wobble slightly; let it cool slowly in the oven with the door ajar.": ("يجب أن يبقى الوسط مهتزاً قليلاً؛ اتركها تبرد ببطء داخل الفرن والباب موارب.", "Ortası hâlâ hafifçe titremeli; kapağı aralık fırında yavaşça soğutun."),
    "Pour the cool syrup over it while it is still hot.": ("اسكب الشيرة الباردة عليها وهي ساخنة.", "Hâlâ sıcakken üzerine soğuk şerbeti dökün."),
    "Cut it before baking.": ("قطّعها قبل الخَبز.", "Pişirmeden önce dilimleyin."),
    "Brush the top with egg or yogurt and cut it before baking.": ("ادهن الوجه بالبيض أو الزبادي وقطّعها قبل الخَبز.", "Üzerine yumurta veya yoğurt sürün ve pişirmeden önce dilimleyin."),
    "Let it rest 10 minutes before serving so it holds its shape.": ("اتركها ترتاح 10 دقائق قبل التقديم حتى تتماسك.", "Şeklini koruması için servisten önce 10 dakika dinlendirin."),
    "Cover the edges with foil if they brown too fast.": ("غطّ الأطراف بورق الألمنيوم إذا تحمّرت بسرعة.", "Kenarlar çok hızlı kızarırsa folyoyla kapatın."),
    "monstera": ("مونستيرا", "Monstera (deve tabanı)"), "orchid": ("أوركيد", "Orkide"), "zz plant": ("زاميا", "Zamia"),
    "jade plant": ("شجرة اليشم", "Yeşim bitkisi"), "rosemary": ("إكليل الجبل", "Biberiye"), "lavender": ("لافندر", "Lavanta"),
    "geranium": ("جيرانيوم", "Sardunya"), "hibiscus": ("كركديه", "Hibiskus"), "chili pepper": ("شطة", "Acı biber"),
    "lemon tree": ("شجرة ليمون", "Limon ağacı"),
    "Check the pile for light grey, cream or beige items: in a photo they look white, so wash them at 30-40°C instead.": ("تأكد من عدم وجود قطع رمادية فاتحة أو كريمية أو بيج: تبدو بيضاء في الصورة، فاغسلها على 30-40°م بدلاً من ذلك.", "Yığında açık gri, krem veya bej parça var mı bakın: fotoğrafta beyaz görünürler, onları 30-40°C'de yıkayın."),
    "The light surface around the clothes was not counted.": ("لم نحسب السطح الفاتح المحيط بالملابس.", "Giysilerin çevresindeki açık renkli yüzey hesaba katılmadı."),
    "The photo could not be analysed right now.": ("تعذّر تحليل الصورة الآن.", "Fotoğraf şu anda analiz edilemedi."),
    "The photo is too large (15 MB maximum).": ("الصورة كبيرة جداً (الحد الأقصى 15 ميغابايت).", "Fotoğraf çok büyük (en fazla 15 MB)."),
    "The text is too long (500 characters maximum).": ("النص طويل جداً (الحد الأقصى 500 حرف).", "Metin çok uzun (en fazla 500 karakter)."),
    "Something went wrong on the server.": ("حدث خطأ في الخادم.", "Sunucuda bir hata oluştu."),
}

_GROUP = {"white": ("البيضاء", "beyaz"), "dark": ("الغامقة", "koyu"), "color": ("الملوّنة", "renkli")}


def _pick(lang, ar, tr):
    return ar if lang == "ar" else tr


def _list(csv, lang):
    sep = "، " if lang == "ar" else ", "
    return sep.join(t(x, lang) for x in csv.split(", "))


def _oven_summary(m, lang):
    parts = []
    for seg in m.group(0).split(", "):
        food, temp, mins = re.match(r"^(.+): (\d+)°C / (\d+) min$", seg).groups()
        parts.append(_pick(lang, f"{t(food, lang)}: {temp}°م / {mins} دقيقة", f"{t(food, lang)}: {temp}°C / {mins} dk"))
    return ("، " if lang == "ar" else ", ").join(parts)


# (regex, function(match, lang) -> translated string)
PATTERNS = [
    (re.compile(r"^([\d.]+) kg is too much for one batch of (.+): the limit is ([\d.]+) kg\. Split it into smaller batches\.$"),
     lambda m, l: _pick(l, f"{m[1]} كغ كثير على دفعة واحدة ({t(m[2], l)}): الحد الأقصى {m[3]} كغ. قسّم الكمية على دفعات أصغر.",
                        f"{m[1]} kg tek seferde çok fazla ({t(m[2], l)}): sınır {m[3]} kg. Daha küçük partilere bölün.")),
    (re.compile(r"^Lightly worn and a small load \(up to ~2 kg\)\? The quick program (.+) saves time and energy\.$"),
     lambda m, l: _pick(l, f"ملابس خفيفة الاتساخ وحمولة صغيرة (حتى 2 كجم تقريباً)؟ البرنامج السريع {m[1]} يوفر الوقت والطاقة.",
                        f"Az kirli ve küçük yük (yaklaşık 2 kg'a kadar)? Hızlı {m[1]} programı zaman ve enerji tasarrufu sağlar.")),
    (re.compile(r"^(\d+) load\(s\): (.+)$"),
     lambda m, l: _pick(l, f"{m[1]} دفعة: {_list(m[2], l)}", f"{m[1]} yük: {_list(m[2], l)}")),
    (re.compile(r"^(Cold|Warm|Hot) water \(~(\d+)°C\), filled by hand$"),
     lambda m, l: _pick(l, f"ماء {t(m[1], l)} (~{m[2]}°C)، يُملأ يدوياً", f"{t(m[1], l)} su (~{m[2]}°C), elle doldurulur")),
    (re.compile(r"^Only a few (white|dark|color) items: washed with the (white|dark|color) load, cold, to protect colours\.$"),
     lambda m, l: _pick(l, f"عدد قليل من القطع {_GROUP[m[1]][0]}: تُغسل مع الدفعة {_GROUP[m[2]][0]} بماء بارد لحماية الألوان.",
                        f"Az sayıda {_GROUP[m[1]][1]} parça var: {_GROUP[m[2]][1]} yükle birlikte soğuk suda yıkanır; renkleri korumak için.")),
    (re.compile(r"^(\d+) recipe\(s\) ready to cook$"),
     lambda m, l: _pick(l, f"{m[1]} وصفة جاهزة للطبخ", f"{m[1]} tarif pişirmeye hazır")),
    (re.compile(r"^Could not read the photo automatically \((.*)\) Using the typed (?:ingredients|food|clothes) only\.$"),
     lambda m, l: _pick(l, f"تعذّرت قراءة الصورة تلقائياً ({t(m[1], l)}). سيتم الاعتماد على ما كتبته فقط.",
                        f"Fotoğraf otomatik okunamadı ({t(m[1], l)}). Yalnızca yazdıklarınız kullanılıyor.")),
    (re.compile(r"^Could not read the photo automatically \((.*)\)$"),
     lambda m, l: _pick(l, f"تعذّرت قراءة الصورة تلقائياً ({t(m[1], l)}).", f"Fotoğraf otomatik okunamadı ({t(m[1], l)}).")),
    (re.compile(r"^No weight given for (.+): assumed ([\d.]+) kg\.$"),
     lambda m, l: _pick(l, f"لم يُحدَّد وزن {t(m[1], l)}: تم افتراض {m[2]} كغ.", f"{t(m[1], l)} için ağırlık girilmedi: {m[2]} kg varsayıldı.")),
    (re.compile(r"^Not used in our recipes: (.+)\.$"),
     lambda m, l: _pick(l, f"غير مستخدم في وصفاتنا: {m[1]}.", f"Tariflerimizde kullanılmıyor: {m[1]}.")),
    (re.compile(r"^Not recognised: (.+?)\. Supported: (.+)\.$"),
     lambda m, l: _pick(l, f"غير معروف: {m[1]}. المدعوم: {_list(m[2], l)}.", f"Tanınmadı: {m[1]}. Desteklenenler: {_list(m[2], l)}.")),
    (re.compile(r"^You can cook these together at (\d+)°C\. Start the (.+) first and add the quicker items so everything finishes at the same time\.$"),
     lambda m, l: _pick(l, f"يمكنك طهيها معاً على {m[1]}°م. ابدأ بـ{t(m[2], l)} أولاً ثم أضف الأصناف الأسرع لينتهي الجميع في الوقت نفسه.",
                        f"Bunları birlikte {m[1]}°C'de pişirebilirsiniz. Önce {t(m[2], l)} ile başlayın, daha hızlı pişenleri sonradan ekleyin; hepsi aynı anda bitsin.")),
    (re.compile(r"^[^:,]+: \d+°C / \d+ min(?:, [^:,]+: \d+°C / \d+ min)*$"), _oven_summary),
    (re.compile(r"^I need at least a top and a bottom \(or a dress\)\. Not recognised: (.*)$"),
     lambda m, l: _pick(l, f"أحتاج على الأقل إلى قطعة علوية وأخرى سفلية (أو فستان). غير معروف: {m[1]}",
                        f"En az bir üst ve bir alt (veya elbise) gerekli. Tanınmadı: {m[1]}")),
    (re.compile(r"^(Plant|[a-z ]+): (.+)$"),  # plant summary "basil: Water now: ..."
     lambda m, l: f"{t(m[1], l)}: {t(m[2], l)}"),
    (re.compile(r"^Not yet\. Check the soil again in (\d+) day\(s\)\.$"),
     lambda m, l: _pick(l, f"ليس بعد. افحص التربة مرة أخرى بعد {m[1]} يوم.", f"Henüz değil. Toprağı {m[1]} gün sonra tekrar kontrol edin.")),
]


def t(s, lang):
    """Translate one string (unknown strings are returned unchanged)."""
    if lang not in _IDX or not isinstance(s, str) or len(s) > MAX_SENTENCE:
        return s
    hit = TR.get(s)
    if hit:
        return hit[_IDX[lang]]
    for rx, fn in PATTERNS:
        m = rx.match(s)
        if m:
            return fn(m, lang)
    return s


def translate(obj, lang):
    """Recursively translate every string in a result (except code-like keys)."""
    if lang not in _IDX:
        return obj
    if isinstance(obj, str):
        return t(obj, lang)
    if isinstance(obj, list):
        return [translate(x, lang) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k in SKIP_KEYS else translate(v, lang)) for k, v in obj.items()}
    return obj


def translate_catalogue(catalogue, lang):
    """Translate appliance names/types/field labels; option *values* and ids stay untouched."""
    if lang not in _IDX:
        return catalogue
    out = []
    for a in catalogue:
        out.append({
            "id": a["id"], "name": t(a["name"], lang),
            "types": [{"id": x["id"], "label": t(x["label"], lang)} for x in a["types"]],
            "fields": [{**f, "label": t(f["label"], lang),
                        **({"options": [[v, t(lbl, lang)] for v, lbl in f["options"]]} if "options" in f else {})}
                       for f in a["fields"]],
        })
    return out
