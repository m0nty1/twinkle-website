#!/usr/bin/env python3
"""Twinkle static site generator. Stdlib only.
Usage: python3 build.py <catalog.json> <out_dir> [--shop https://shop.twinkle-eg.com] [--base https://www.twinkle-eg.com]
Pages: / (Arabic, RTL)  /en/ (English)  /collections/<slug>  /products/<slug>  /pages/<slug>  + sitemap, robots, search index."""
import json, os, sys, html, re, shutil, argparse, datetime

ap = argparse.ArgumentParser()
ap.add_argument('catalog'); ap.add_argument('out')
ap.add_argument('--shop', default='https://shop.twinkle-eg.com')
ap.add_argument('--base', default='https://www.twinkle-eg.com')
ap.add_argument('--img', default='remote', help='remote = EasyOrder CDN urls, local = /p/<id>.webp')
ap.add_argument('--prototype', action='store_true', help='show the concept switcher')
ap.add_argument('--root', default='', help='path prefix when served from a sub-folder, e.g. /twinkle-website (GitHub Pages project site)')
ap.add_argument('--noindex', action='store_true', help='preview build: tell search engines not to index it')
A = ap.parse_args()
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
OUT = A.out
WA = '201112311525'
VER = datetime.datetime.now().strftime('%Y%m%d%H%M')
E = html.escape

P = json.load(open(A.catalog))
P.sort(key=lambda p: (p.get('position') or 0, p['name']))

T = {
 'ar': {
  'dir': 'rtl', 'other': 'en', 'other_label': 'EN', 'home': 'الرئيسية',
  'nav': [('women', 'حريمي'), ('men', 'رجالي'), ('unisex', 'للجنسين'), ('oils', 'زيوت'), ('accessories', 'إكسسوارات')],
  'search': 'ابحث', 'search_ph': 'اكتب اسم العطر أو البرند…', 'shop': 'المتجر', 'menu': 'القائمة',
  'anat_eyebrow': 'مراحل الريحة', 'anat_title': 'البرفان بيتغير عليك إزاي؟',
  'anat': [('الافتتاحية', 'أول ربع ساعة', 'أول ما ترشّ بتشم برجموت وليمون وفلفل وردي. دي بتطير بسرعة.'),
           ('القلب', 'من ساعة لـ ٤ ساعات', 'بعد شوية يبان الورد والياسمين. ودي الريحة اللي هتفضل معاك أغلب اليوم.'),
           ('القاعدة', 'لآخر اليوم', 'في الآخر بيفضل العود والعنبر والفانيليا والمسك. ودي اللي بتلاقيها في هدومك تاني يوم.')],
  'vband': ['تويـنكل', 'العطر اللي بيلمع زيّك'],
  'hero_l1': 'العطر اللي', 'hero_l2': 'بيلمع زيّك', 'hero_p': 'ريحة البرفانات اللي بتحبها، متركبة عندنا في مصر وبتثبت معاك اليوم كله. والسعر يفرق معاك كتير.',
  'hero_cta': 'شوف العطور', 'hero_cta2': 'الأكثر مبيعاً',
  'marquee': ['الدفع عند الاستلام', 'بنشحن لكل المحافظات', 'تقدر تشمّه في الفرع الأول', 'متركب في مصر'],
  'cats_eyebrow': 'الأقسام', 'cats_title': 'تحب تبدأ منين؟', 'view_all': 'شوف الكل',
  'tiles': {'women': ('حريمي', 'ورد، فانيلا، مسك'), 'men': ('رجالي', 'خشب، توابل، جلد'), 'unisex': ('للجنسين', 'للكل'),
            'oils': ('زيوت عطرية', 'تركيز أعلى'), 'oriental': ('الشرقي', 'عود وعنبر'), 'accessories': ('إكسسوارات', 'سلاسل وأساور وحلقان')},
  'best_eyebrow': 'الأكثر طلباً', 'best_title': 'اللي الناس بترجعله تاني',
  'story_eyebrow': 'مين إحنا', 'story_title': 'بدأت <em>بصاحبين</em>',
  'story_p': 'أيمن وعلي صحاب من زمان. علي هو اللي بيركّب كل عطر بإيده، ويفضل يظبط فيه لحد ما يبقى قريب من الأصلي ويثبت على الجلد. الفكرة بسيطة: ريحة حلوة من غير ما تدفع تمن الاسم.',
  'stats': [('+480', 'عطر وزيت'), ('3', 'فروع في القاهرة'), ('4.8★', 'تقييم Google')],
  'story_cta': 'اعرف أكتر',
  'mood_eyebrow': 'مش عارف تختار؟', 'mood_title': 'اختار على مزاجك',
  'moods': [('fresh', '🌊', 'منعش', 'حمضيات وبحر للصبح', '#5fb3d9'), ('sweet', '🍯', 'حلو', 'فانيلا وكراميل', '#e9a35b'),
            ('woody', '🌲', 'خشبي', 'صندل وأرز', '#8a6a3f'), ('oud', '🔥', 'عود وشرقي', 'عود وعنبر وبخور', '#a33b2a')],
  'rev_eyebrow': 'من جوجل', 'rev_title': 'اللي الناس كتبوه علينا',
  'reviews': [('أحلى حاجة إن الريحة ثابتة لآخر اليوم، وناس كتير سألتني لابسة إيه.', 'عميلة من التجمع'),
              ('جربت الأصلي وجربت Twinkle، بصراحة الفرق مش باين والسعر مفيش مقارنة.', 'عميل من مدينة نصر'),
              ('التغليف شيك جداً وجه في يوم واحد. هشتري تاني أكيد.', 'عميلة من الإسكندرية')],
  'branches_eyebrow': 'فروعنا', 'branches_title': 'تعالى شمّ بنفسك',
  'branches': [('سفن ستارز مول', 'الدور الأرضي جنب صيدلية سيف، التجمع · 11 ص – 11 م'), ('كشك كارفور البنفسج', 'جنب مدخل كارفور، البنفسج، التجمع'), ('نادي الأهلي', 'جوه النادي، مدينة نصر')],
  'band_title': 'هتجيبه هدية؟', 'band_p': 'ابعتلنا على واتساب، قولنا هتجيب إيه ولمين، وإحنا نجهزهولك.', 'band_cta': 'كلمنا على واتساب',
  'ft_about': 'عطور مستوحاة من براندات عالمية، بنركّبها هنا في مصر.',
  'ft_shop': 'تسوّق', 'ft_help': 'مساعدة', 'ft_follow': 'تابعنا',
  'help': [('pages/shipping-policy', 'الشحن والتوصيل'), ('pages/refund-policy', 'الاسترجاع'), ('pages/contact', 'تواصل معانا'), ('pages/about', 'عن Twinkle')],
  'rights': 'كل الحقوق محفوظة', 'inspired': 'مستوحى من', 'from': 'من', 'egp': 'ج.م',
  'filters_all': 'الكل', 'sort': [('featured', 'المميز'), ('low', 'السعر: من الأقل'), ('high', 'السعر: من الأعلى'), ('az', 'أبجدي')],
  'products': 'منتج', 'fam': [('fresh', 'منعش'), ('sweet', 'حلو'), ('woody', 'خشبي'), ('floral', 'ورد'), ('oud', 'عود'), ('spicy', 'توابل')],
  'type': 'النوع', 'size': 'الحجم', 'perfume': 'برفان', 'oil': 'زيت', 'buy': 'اطلب دلوقتي', 'wa': 'اسأل على واتساب',
  'perks': ['كاش، إنستاباي أو محفظة', 'القاهرة والجيزة في يومين', 'تبديل سهل'],
  'notes': 'مكونات العطر', 'top': 'الافتتاحية', 'heart': 'القلب', 'base': 'القاعدة',
  'related': 'ممكن يعجبك كمان', 'quick': 'شوف التفاصيل',
  'col': {'women': ('عطور حريمي', 'كل العطور الحريمي عندنا في مكان واحد.'),
          'men': ('عطور رجالي', 'كل العطور الرجالي عندنا في مكان واحد.'),
          'unisex': ('عطور للجنسين', 'روايح تنفع للراجل والست.'),
          'oils': ('زيوت عطرية', 'نفس الروايح بس زيت، وتركيزها أعلى.'),
          'best-sellers': ('الأكثر مبيعاً', 'أكتر حاجات بتتطلب عندنا.'),
          'accessories': ('إكسسوارات Twinkle', 'سلاسل وأساور وحلقان.')},
  'fav_title': 'المفضلة', 'fav_empty': 'لسه مفيش حاجة هنا. دوس على القلب اللي على أي عطر وهيتحفظ هنا.', 'fav_wa': 'ابعت المفضلة على واتساب',
  'seen_title': 'شفتهم قبل كده', 'finder': 'ساعدني أختار', 'share': 'شارك', 'copied': 'اتنسخ اللينك',
  'open_now': 'مفتوح دلوقتي', 'closed_now': 'مقفول دلوقتي', 'directions': 'الاتجاهات',
  'quiz_eyebrow': 'مش عارف تختار؟', 'quiz_title': 'جاوب على ٤ أسئلة ونقولك تجرب إيه',
  'quiz': [('هتجيبه لمين؟', [('women', 'ليا (حريمي)'), ('men', 'ليا (رجالي)'), ('any', 'مش فارقة')]),
           ('بتحب الريحة تبقى عاملة إزاي؟', [('fresh', 'منعشة ونضيفة'), ('sweet', 'حلوة زي الفانيليا'), ('floral', 'ورد'), ('woody', 'خشب'), ('oud', 'عود وعنبر'), ('spicy', 'فيها توابل')]),
           ('هتحطه إمتى أكتر؟', [('day', 'الصبح والشغل'), ('night', 'خروجات بالليل'), ('all', 'كل يوم وأي وقت')]),
           ('ميزانيتك للـ ٦٠ مل؟', [('599', 'لحد 599 ج.م'), ('799', 'لحد 799 ج.م'), ('any', 'مش فارقة')])],
  'quiz_res': 'دي أقرب حاجات ليك', 'quiz_again': 'جاوب تاني', 'quiz_wa': 'اسأل فريقنا على واتساب', 'next': 'التالي', 'back': 'رجوع',
  'about_title': 'حكاية Twinkle', 'tagline': 'العطر اللي بيلمع زيّك',
 },
 'en': {
  'dir': 'ltr', 'other': 'ar', 'other_label': 'عربي', 'home': 'Home',
  'nav': [('women', 'Women'), ('men', 'Men'), ('unisex', 'Unisex'), ('oils', 'Oils'), ('accessories', 'Accessories')],
  'search': 'Search', 'search_ph': 'Search a scent or the original brand…', 'shop': 'Shop', 'menu': 'Menu',
  'anat_eyebrow': 'Notes 101', 'anat_title': 'How a perfume changes on you',
  'anat': [('Top notes', 'First 15 minutes', 'Right after you spray: bergamot, lemon, pink pepper. These fade fast.'),
           ('Heart', '1 to 4 hours', 'Then rose and jasmine come through. This is what you smell most of the day.'),
           ('Base', 'End of the day', 'Oud, amber, vanilla and musk stay last. That is what you still smell on your shirt the next day.')],
  'vband': ['Twinkle', 'Find the one that twinkles'],
  'hero_l1': 'Find the one', 'hero_l2': 'that twinkles like you', 'hero_p': 'The perfumes you already love, blended here in Egypt. They last all day and cost a lot less.',
  'hero_cta': 'See the perfumes', 'hero_cta2': 'Best sellers',
  'marquee': ['Cash on delivery', 'We ship to every governorate', 'Smell it in a branch first', 'Made in Egypt'],
  'cats_eyebrow': 'Shop', 'cats_title': 'Where do you want to start?', 'view_all': 'View all',
  'tiles': {'women': ('Women', 'Rose, vanilla, musk'), 'men': ('Men', 'Woods, spice, leather'), 'unisex': ('Unisex', 'For everyone'),
            'oils': ('Perfume oils', 'Richer concentration'), 'oriental': ('Oriental', 'Oud and amber'), 'accessories': ('Accessories', 'Necklaces, bracelets, earrings')},
  'best_eyebrow': 'Best sellers', 'best_title': 'What people reorder',
  'story_eyebrow': 'Who we are', 'story_title': 'It started with <em>two friends</em>',
  'story_p': 'Ayman and Ali have been friends for years. Ali mixes every scent himself and keeps adjusting it until it is close to the original and stays on your skin. The idea is simple: smell great without paying for the brand name.',
  'stats': [('480+', 'Scents & oils'), ('3', 'Cairo boutiques'), ('4.8★', 'Google rating')],
  'story_cta': 'Read more',
  'mood_eyebrow': 'Not sure where to start?', 'mood_title': 'Pick by mood',
  'moods': [('fresh', '🌊', 'Fresh', 'Citrus & sea, for daytime', '#5fb3d9'), ('sweet', '🍯', 'Sweet', 'Vanilla & caramel', '#e9a35b'),
            ('woody', '🌲', 'Woody', 'Sandalwood & cedar', '#8a6a3f'), ('oud', '🔥', 'Oud & Oriental', 'Oud, amber, incense', '#a33b2a')],
  'rev_eyebrow': 'From Google', 'rev_title': 'What people wrote about us',
  'reviews': [('It lasts until the end of the day — people keep asking what I’m wearing.', 'Customer, New Cairo'),
              ('I tried the original and Twinkle side by side. Honestly, hard to tell — and the price is no contest.', 'Customer, Nasr City'),
              ('Beautiful packaging and it arrived the next day. Ordering again.', 'Customer, Alexandria')],
  'branches_eyebrow': 'Branches', 'branches_title': 'Come smell it yourself',
  'branches': [('Seven Stars Mall', 'Ground floor next to Seif Pharmacy, New Cairo · 11am – 11pm'), ('Carrefour El Banafseg kiosk', 'Next to the Carrefour entrance, El Banafseg, New Cairo'), ('Al Ahly Club', 'Inside the club, Nasr City')],
  'band_title': 'Buying it as a gift?', 'band_p': 'Message us on WhatsApp, tell us what you want and who it is for, and we will get it ready.', 'band_cta': 'Message us on WhatsApp',
  'ft_about': 'Perfumes inspired by big international brands, blended here in Egypt.',
  'ft_shop': 'Shop', 'ft_help': 'Help', 'ft_follow': 'Follow',
  'help': [('pages/shipping-policy', 'Shipping'), ('pages/refund-policy', 'Returns'), ('pages/contact', 'Contact'), ('pages/about', 'About Twinkle')],
  'rights': 'All rights reserved', 'inspired': 'Inspired by', 'from': 'From', 'egp': 'EGP',
  'filters_all': 'All', 'sort': [('featured', 'Featured'), ('low', 'Price: low to high'), ('high', 'Price: high to low'), ('az', 'A–Z')],
  'products': 'products', 'fam': [('fresh', 'Fresh'), ('sweet', 'Sweet'), ('woody', 'Woody'), ('floral', 'Floral'), ('oud', 'Oud'), ('spicy', 'Spicy')],
  'type': 'Type', 'size': 'Size', 'perfume': 'Perfume', 'oil': 'Oil', 'buy': 'Buy now', 'wa': 'Ask on WhatsApp',
  'perks': ['Cash, InstaPay or wallet', 'Cairo & Giza in 2 days', 'Easy exchange'],
  'notes': 'Fragrance notes', 'top': 'Top', 'heart': 'Heart', 'base': 'Base',
  'related': 'You might also like', 'quick': 'View details',
  'col': {'women': ('Women’s perfumes', 'All our women’s perfumes in one place.'),
          'men': ('Men’s perfumes', 'All our men’s perfumes in one place.'),
          'unisex': ('Unisex perfumes', 'Scents that work for anyone.'),
          'oils': ('Perfume oils', 'The same scents as oil, more concentrated.'),
          'best-sellers': ('Best sellers', 'What sells the most.'),
          'accessories': ('Twinkle accessories', 'Necklaces, bracelets and earrings.')},
  'fav_title': 'Favourites', 'fav_empty': 'Nothing here yet. Tap the heart on any perfume and it will be saved here.', 'fav_wa': 'Send my favourites on WhatsApp',
  'seen_title': 'You looked at these', 'finder': 'Help me choose', 'share': 'Share', 'copied': 'Link copied',
  'open_now': 'Open now', 'closed_now': 'Closed now', 'directions': 'Directions',
  'quiz_eyebrow': 'Not sure?', 'quiz_title': 'Answer 4 questions and we will tell you what to try',
  'quiz': [('Who is it for?', [('women', 'Me (women)'), ('men', 'Me (men)'), ('any', 'Doesn’t matter')]),
           ('What kind of smell do you like?', [('fresh', 'Fresh and clean'), ('sweet', 'Sweet, like vanilla'), ('floral', 'Flowers'), ('woody', 'Wood'), ('oud', 'Oud and amber'), ('spicy', 'A bit spicy')]),
           ('When will you wear it most?', [('day', 'Daytime and work'), ('night', 'Nights out'), ('all', 'Every day')]),
           ('Budget for 60 ml?', [('599', 'Up to EGP 599'), ('799', 'Up to EGP 799'), ('any', 'Doesn’t matter')])],
  'quiz_res': 'These are the closest to what you want', 'quiz_again': 'Start again', 'quiz_wa': 'Ask our team on WhatsApp', 'next': 'Next', 'back': 'Back',
  'about_title': 'The Twinkle story', 'tagline': 'Find the one that twinkles like you',
 }}

REVIEWS = [('Mohamed A.', 'يا ناس دا احلي براند عطور الواحد شافو في الدينا شكرا تونكل ع التوفير اللي انتو وافرتهلنا'),
 ('Ammar Y.', 'Very long lasting and after washing my t shirt el perfume still on my t shirt'), ('Mema H.', 'عطور جميله جدا وثبتها تحفه'),
 ('Ahmed R.', 'Very friendly and professional and premium quality 👌'), ('Mohamed M.', 'الريحه ما شاء الله ثابته وقويه والشباب ما شاء الله عليهم محترمين جدا'),
 ('Kholoud M.', 'Soo good perfumes and long lasting'), ('Ahmed E.', 'اجود و انضف برفيوم لأني بشتري الاصلي و هم اقرب ناس للاصلي'),
 ('Belal A.', 'A7la 3otor fe masr thx twinkle 🤩'), ('عبدالاله ش.', 'ثبات وفوحان رهيب 😍😍'), ('Mahmoud E.', 'Very good quality and good prices'),
 ('Maged E.', 'ممتاز عن تجربة واحترام في التعامل'), ('Hossam R.', 'احلى براند في العطور شوفتو في حياتي')]
COL_IMG = {'women': 'cat-women', 'men': 'cat-men', 'unisex': 'cat-unisex', 'oils': 'cat-best', 'best-sellers': 'cat-best', 'accessories': 'cat-acc'}
FAM_WORDS = {'fresh': ['fresh', 'citrus', 'aquatic', 'marine', 'green', 'ozonic'], 'sweet': ['sweet', 'vanilla', 'caramel', 'gourmand', 'fruity', 'honey'],
             'woody': ['woody', 'wood', 'earthy', 'mossy'], 'floral': ['floral', 'rose', 'white floral', 'powdery', 'iris', 'violet', 'tuberose'],
             'oud': ['oud', 'amber', 'smoky', 'balsamic', 'incense', 'leather', 'animalic', 'musky'], 'spicy': ['spicy', 'warm spicy', 'fresh spicy', 'cinnamon']}

ICON = {
 'fav': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11Z"/><circle cx="12" cy="10" r="2.2"/></svg>',
 'share': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 15V3m-4 4 4-4 4 4M5 12v7h14v-7"/></svg>',
 'spark': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2c.6 4.8 2.6 7.4 8 8-5.4.6-7.4 3.2-8 8-.6-4.8-2.6-7.4-8-8 5.4-.6 7.4-3.2 8-8Z"/></svg>',
 'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>',
 'bag': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 8h14l-1 12H6L5 8Z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>',
 'menu': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 8h16M4 16h10"/></svg>',
 'close': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m6 6 12 12M18 6 6 18"/></svg>',
 'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M5 12h14m-5-5 5 5-5 5"/></svg>',
 'ne': '<svg width="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M7 17 17 7M8 7h9v9"/></svg>',
 'wa': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.1s.9 2.4 1 2.6c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>',
 'truck': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.5"/><circle cx="17" cy="17.5" r="1.5"/></svg>',
 'cash': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/></svg>',
 'store': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 10v10h16V10M3 10l2-6h14l2 6H3Z"/></svg>',
 'ig': '<svg width="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/></svg>',
}


def url(lang, path=''):
    path = path.strip('/')
    pre = '' if lang == 'ar' else 'en/'
    return '/' + pre + (path + '/' if path else '')


def img_src(p, size=480):
    if A.img == 'local' and os.path.exists(os.path.join(OUT, 'p', f'{p["id"]}-{size}.webp')):
        return f'/p/{p["id"]}-{size}.webp'
    return p['thumb'] or ''


def price(lang, n):
    if n is None:
        return ''
    return f'{n:,} {T[lang]["egp"]}' if lang == 'ar' else f'{T[lang]["egp"]} {n:,}'


def display_name(p, lang):
    """Returns (eyebrow, title, brand)"""
    if 'accessories' in p['cats']:
        return ('Twinkle', p['ar']['title'] if lang == 'ar' and p.get('ar') else p['name'], '')
    m = re.match(r'(?:Inspired by\s+)?(.+?)\s+[–-]\s+(.+)$', p['name'], re.I)
    if lang == 'ar' and p.get('inspired_ar'):
        mm = re.match(r'(.+?)\s+[–-]\s+(.+)$', p['inspired_ar'])
        if mm:
            return (T[lang]['inspired'] + ' ' + mm.group(2), mm.group(1), mm.group(2))
    if m:
        return (T[lang]['inspired'] + ' ' + m.group(2), m.group(1), m.group(2))
    return ('Twinkle', re.sub(r'^Inspired by\s+', '', p['name'], flags=re.I), '')


def families(p):
    acc = ''
    for s in (p.get('en') or {}).get('sections', []):
        if 'accord' in s['title'].lower():
            acc = ' '.join(r[0].lower() for r in s['rows'][:4])
    return ' '.join(k for k, ws in FAM_WORDS.items() if any(w in acc for w in ws))


BR_MAP = ['Seven Stars Mall New Cairo', 'Carrefour El Banafseg New Cairo', 'Al Ahly Club Nasr City']
BR_HOURS = [(11, 23), None, None]


def branches_html(lang):
    t = T[lang]
    out = ''
    for i, (n, a) in enumerate(t['branches']):
        h = BR_HOURS[i]
        badge = f'<span class="open-badge" data-open="{h[0]}-{h[1]}"></span>' if h else ''
        q = BR_MAP[i].replace(' ', '+')
        out += (f'<div class="branch rv"><b>{n} {badge}</b><span class="muted">{a}</span>'
                f'<a class="link-arrow" href="https://www.google.com/maps/search/?api=1&amp;query={q}" rel="noopener">{ICON["pin"]} {t["directions"]}</a></div>')
    return out


def card(p, lang, eager=False):
    eb, name, _ = display_name(p, lang)
    pr = p['from']
    lab = T[lang]['from'] + ' ' if len({s['price'] for s in p['sizes']}) > 1 else ''
    best = '<span class="card__badge">' + ('الأكثر مبيعاً' if lang == 'ar' else 'Best seller') + '</span>' if 'best-sellers' in p['cats'] else ''
    return (f'<a class="card" href="{url(lang, "products/" + p["slug"])}" data-p="{pr or 0}" data-o="{p.get("_o", 0)}" data-n="{E(name)}" data-f="{families(p)}">'
            f'<div class="card__img">{best}<img src="{img_src(p)}" alt="{E(p["name"])}" width="480" height="480" loading="{"eager" if eager else "lazy"}" decoding="async">'
            f'<span class="card__quick">{T[lang]["quick"]}</span><button class="fav" type="button" data-fav="{p["slug"]}" aria-label="{T[lang]["fav_title"]}" aria-pressed="false">{ICON["fav"]}</button></div>'
            f'<div><div class="card__in">{E(eb)}</div><h3 class="card__name">{E(name)}</h3>'
            f'<div class="card__price">{lab}{price(lang, pr)}</div></div></a>')


def pic(name, alt='', cls='', eager=False, sizes='100vw'):
    return (f'<img class="{cls}" src="/assets/img/{name}-1920.webp" srcset="/assets/img/{name}-900.webp 900w, /assets/img/{name}-1920.webp 1920w" '
            f'sizes="{sizes}" alt="{E(alt)}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">')


def layout(lang, path, title, desc, body, page='', head_extra='', og_img=None, alt_path=None, solid=True):
    t = T[lang]
    other = t['other']
    alt_path = path if alt_path is None else alt_path
    canon = A.base + url(lang, path)
    alts = f'<link rel="alternate" hreflang="ar" href="{A.base + url("ar", alt_path)}"><link rel="alternate" hreflang="en" href="{A.base + url("en", alt_path)}"><link rel="alternate" hreflang="x-default" href="{A.base + url("ar", alt_path)}">'
    nav = ''.join(f'<a href="{url(lang, "collections/" + k)}">{v}</a>' for k, v in t['nav'])
    dnav = ''.join(f'<a class="big" href="{url(lang, "collections/" + k)}">{v}</a>' for k, v in t['nav'])
    theme = 'noir'
    concept = ('<div class="concept" role="group" aria-label="Design concept"><span>Concept</span>'
               '<button data-t="noir">Noir</button><button data-t="ivory">Ivory</button><button data-t="pop">Pop</button></div>') if A.prototype else ''
    og = og_img or A.base + '/assets/img/story-glow-1920.webp'
    hints = ['Baccarat', 'Sauvage', 'Oud', 'Vanilla', 'Dior', 'YSL']
    return f'''<!doctype html>
<html lang="{lang}" dir="{t['dir']}" data-theme="{theme}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">{'<meta name="robots" content="noindex">' if A.noindex else ''}
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">{alts}
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{og}"><meta property="og:url" content="{canon}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d0b09">
<link rel="icon" href="/assets/logo/twinkle-favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/assets/logo/twinkle-favicon-180.png">
<link rel="preload" href="/assets/fonts/{'Amiri-400-arabic' if lang == 'ar' else 'CormorantGaramond-500-latin'}.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts.css?v={VER}"><link rel="stylesheet" href="/assets/styles.css?v={VER}">
<script>try{{var t=localStorage.tw_theme;if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<script type="speculationrules">{{"prerender":[{{"where":{{"href_matches":"/*"}},"eagerness":"moderate"}}]}}</script>
{head_extra}
</head>
<body class="{page}">
<a class="sr" href="#main">Skip</a>
<header class="hdr{' hdr--solid' if solid else ''}"><div class="wrap hdr__in">
 <nav class="hdr__nav" aria-label="main">{nav}</nav>
 <button class="icon-btn menu-btn" data-open-menu aria-label="{t['menu']}">{ICON['menu']}</button>
 <a class="hdr__logo" href="{url(lang)}" aria-label="Twinkle"><img class="logo-light" src="/assets/logo/twinkle-logo-horizontal-white-text.svg" alt="Twinkle Perfume" width="150" height="34"><img class="logo-dark" src="/assets/logo/twinkle-logo-horizontal.svg" alt="" width="150" height="34"></a>
 <div class="hdr__tools">
  <a class="lang" href="{url(other, alt_path)}" hreflang="{other}">{t['other_label']}</a>
  <button class="icon-btn" data-open-search aria-label="{t['search']}">{ICON['search']}</button>
  <a class="icon-btn fav-link" href="{url(lang, 'pages/favorites')}" aria-label="{t['fav_title']}">{ICON['fav']}<span class="fav-count" hidden></span></a>
  <a class="icon-btn" href="{A.shop}/cart" aria-label="{t['shop']}">{ICON['bag']}</a>
 </div></div></header>
<div class="drawer"><div class="drawer__bg" data-close-menu></div><nav class="drawer__panel">
 <button class="icon-btn" data-close-menu aria-label="close">{ICON['close']}</button>{dnav}
 <a class="big" href="{url(lang, 'pages/finder')}">{t['finder']} ✦</a><a class="big" href="{url(lang, 'pages/favorites')}">{t['fav_title']}</a><a class="big" href="{url(lang, 'pages/about')}">{t['about_title']}</a>
 <div class="drawer__foot"><a class="btn btn--ghost" href="{url(other, alt_path)}">{t['other_label']}</a><a class="btn" href="https://wa.me/{WA}">{ICON['wa']} WhatsApp</a></div>
</nav></div>
<main id="main" data-idx="{url(lang)}search.json" data-wa="{WA}">{body}</main>
<footer class="ftr"><div class="wrap">
 <div class="ftr__grid">
  <div><img src="/assets/logo/twinkle-star.svg" alt="" width="54" height="54" loading="lazy"><p class="muted" style="max-width:340px">{t['ft_about']}</p></div>
  <div><h4>{t['ft_shop']}</h4><ul>{''.join(f'<li><a href="{url(lang, "collections/" + k)}">{v}</a></li>' for k, v in t['nav'])}</ul></div>
  <div><h4>{t['ft_help']}</h4><ul>{''.join(f'<li><a href="{url(lang, k) if k == "pages/about" else A.shop + "/" + k}">{v}</a></li>' for k, v in t['help'])}</ul></div>
  <div><h4>{t['ft_follow']}</h4><ul><li><a href="https://www.instagram.com/twinkleperfume/" rel="noopener">Instagram</a></li><li><a href="https://www.facebook.com/twinkle.perfumes" rel="noopener">Facebook</a></li><li><a href="https://www.tiktok.com/@twinkleperfumes" rel="noopener">TikTok</a></li><li><a href="https://wa.me/{WA}">WhatsApp</a></li><li><a href="mailto:perfumetwinkle@gmail.com">perfumetwinkle@gmail.com</a></li></ul></div>
 </div>
 <div class="ftr__big" aria-hidden="true">Twinkle</div>
 <div class="ftr__legal"><span>© {datetime.date.today().year} Twinkle Perfume. {t['rights']}.</span><span>{t['tagline']}</span></div>
</div></footer>
<div class="search" data-index="{url(lang)}search.json" role="dialog" aria-label="{t['search']}"><div class="wrap">
 <div class="search__bar">{ICON['search']}<input id="q" type="search" placeholder="{t['search_ph']}" autocomplete="off"><button class="icon-btn" data-close-search aria-label="close">{ICON['close']}</button></div>
 <div class="search__hint">{''.join(f'<button class="chip">{h}</button>' for h in hints)}</div>
 <div class="search__res" id="sres"></div></div></div>
{concept}
<div class="sprog" aria-hidden="true"></div><div class="cursor" aria-hidden="true"><span>{'شوف' if lang == 'ar' else 'View'}</span></div>
<script src="/assets/app.js?v={VER}" defer></script>
</body></html>'''


ROOT = A.root.rstrip('/')


def rooted(s, path):
    """Prefix every site-absolute URL with --root (GitHub Pages project sites live under /<repo>/)."""
    if not ROOT:
        return s
    if path.endswith('.json'):
        return re.sub(r'":"/(?!/)', '":"' + ROOT + '/', s)
    if path.endswith('.xml') or path.endswith('.txt'):
        return s
    s = re.sub(r'((?:href|src|data-index|action|data-src)=")/(?!/)', r'\1' + ROOT + '/', s)
    s = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r'(^|,\s*)/(?!/)', r'\1' + ROOT + '/', m.group(1)) + '"', s)
    return re.sub(r'url\((["\']?)/(?!/)', r'url(\1' + ROOT + '/', s)


def write(path, s):
    s = rooted(s, path)
    f = os.path.join(OUT, path.strip('/'), 'index.html') if not path.endswith('.json') and not path.endswith('.xml') and not path.endswith('.txt') else os.path.join(OUT, path.strip('/'))
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w').write(s)


def in_cat(c):
    return [p for p in P if c in p['cats']]


def home(lang):
    t = T[lang]
    best = in_cat('best-sellers')
    if len(best) < 8:
        seen = {p['id'] for p in best}
        best += [p for p in P if 'accessories' not in p['cats'] and p['id'] not in seen and p['images']][:8 - len(best)]
        best += [p for p in P if 'accessories' not in p['cats'] and p['id'] not in {x['id'] for x in best}][:10 - len(best)]
    acc = in_cat('accessories')[:10]
    tiles = [('women', 't-women', 'cat-women'), ('men', 't-men', 'cat-men'), ('unisex', 't-unisex', 'cat-unisex'),
             ('oils', 't-oils', 'story-sand'), ('oriental', 't-oriental', 'cat-oriental'), ('accessories', 't-acc', 'cat-acc')]
    tile_html = ''.join(
        f'<a class="tile {cls} rv" href="{url(lang, "collections/" + ("oils" if k == "oriental" else k))}">{pic(im, t["tiles"][k][0], sizes="(max-width:860px) 50vw, 40vw")}'
        f'<span class="arrow">{ICON["ne"]}</span><span><b>{t["tiles"][k][0]}</b><small>{t["tiles"][k][1]}</small></span></a>' for k, cls, im in tiles)
    moods = ''.join(f'<a class="mood rv" style="--c:{c}" href="{url(lang, "collections/women")}?f={k}"><i class="orb"></i><span><b>{n}</b><br><small>{s}</small></span></a>' for k, ic, n, s, c in t['moods'])
    revs = ''.join(f'<figure class="review"><div class="stars">★★★★★</div><p dir="auto">“{E(q)}”</p><figcaption class="muted">{E(w)} · Google</figcaption></figure>' for w, q in REVIEWS)
    brs = branches_html(lang)
    mq = ''.join(f'<span>{m}</span>' for m in t['marquee'] * 2)
    an_img = ['cat-unisex', 'cat-women', 'cat-oriental']
    steps = ''.join(f'<li class="anat__st"><div class="anat__thumb">{pic(an_img[i], "", sizes="100vw")}</div><span class="anat__k">0{i + 1}</span><div><b class="display">{a}</b><small>{b}</small><p class="muted">{c}</p></div></li>' for i, (a, b, c) in enumerate(t['anat']))
    vb = ''.join(f'<span>{t["vband"][0]}</span><em>✦</em><span class="o">{t["vband"][1]}</span><em>✦</em>' for _ in range(3))
    body = f'''
<section class="hero">
 <div class="hero__media">{pic('story-glow', 'Twinkle perfume bottles', 'theme-img theme-img--noir', eager=True)}{pic('hero-ivory', '', 'theme-img theme-img--ivory')}{pic('hero-pop', '', 'theme-img theme-img--pop')}</div><canvas class="hero__dust" aria-hidden="true"></canvas><div class="hero__spot" aria-hidden="true"></div>
 <div class="hero__in"><div class="hero__copy">
  <p class="eyebrow fade-in" style="margin:0 0 18px;opacity:0">Twinkle Perfume · {'القاهرة' if lang == 'ar' else 'Cairo'}</p>
  <h1 class="display h1"><span class="reveal-line"><span>{t['hero_l1']}</span></span><span class="reveal-line"><span>{t['hero_l2']}</span></span></h1>
  <p>{t["hero_p"]}</p>
  <div class="hero__cta fade-in"><a class="btn btn--gold" href="{url(lang, 'collections/women')}">{t['hero_cta']}</a><a class="btn btn--ghost" href="{url(lang, 'collections/best-sellers')}">{t['hero_cta2']}</a></div>
 </div></div>
 <span class="scroll-cue">SCROLL</span>
</section>
<div class="marquee" aria-hidden="true"><div class="marquee__track">{mq}</div></div>
<section class="sec wrap">
 <div class="sec-head"><div><p class="eyebrow">{t['cats_eyebrow']}</p><h2 class="display h2">{t['cats_title']}</h2></div></div>
 <div class="bento">{tile_html}</div>
</section>
<section class="anat" aria-label="{t['anat_eyebrow']}"><div class="anat__pin"><div class="anat__bg" aria-hidden="true"><canvas class="anat__dust"></canvas><i class="anat__glow"></i><i class="anat__glow anat__glow--2"></i></div>
 <div class="anat__text"><p class="eyebrow">{t['anat_eyebrow']}</p><h2 class="display h2">{t['anat_title']}</h2>
  <ol class="anat__steps">{steps}</ol>
  <div class="anat__bar"><i></i></div><p class="anat__hint">{'كمّل نزول' if lang == 'ar' else 'Keep scrolling'} <span>↓</span></p></div>
 <div class="anat__media">{pic('cat-unisex', '', 'anat__img', sizes='(max-width:860px) 100vw, 45vw')}{pic('cat-women', '', 'anat__img', sizes='(max-width:860px) 100vw, 45vw')}{pic('cat-oriental', '', 'anat__img', sizes='(max-width:860px) 100vw, 45vw')}
  <svg class="anat__ring" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="48" pathLength="1"/></svg><span class="anat__num">01</span></div>
</div></section>
<div class="vband" aria-hidden="true"><div class="vband__t">{vb}</div></div>
<section class="sec wrap">
 <div class="sec-head"><div><p class="eyebrow">{t['best_eyebrow']}</p><h2 class="display h2">{t['best_title']}</h2></div><a class="link-arrow" href="{url(lang, 'collections/best-sellers')}">{t['view_all']} {ICON['arrow']}</a></div>
 <div class="rail">{''.join(card(p, lang) for p in best[:10])}</div>
</section>
<section class="sec wrap"><div class="split">
 <div class="split__img rv">{pic('story-choc', 'Twinkle bottles on silk podiums', sizes='(max-width:860px) 100vw, 55vw')}</div>
 <div class="rv"><p class="eyebrow">{t['story_eyebrow']}</p><h2 class="display h2">{t['story_title']}</h2><p class="muted" style="font-size:18px;margin:22px 0 28px">{t['story_p']}</p>
 <a class="btn btn--ghost" href="{url(lang, 'pages/about')}">{t['story_cta']}</a>
 <div class="stats">{''.join(f'<div><b data-count="{a}">{a}</b><small>{b}</small></div>' for a, b in t['stats'])}</div></div>
</div></section>
<section class="sec wrap" style="padding-top:0">
 <div class="sec-head"><div><p class="eyebrow">{t['mood_eyebrow']}</p><h2 class="display h2">{t['mood_title']}</h2></div></div>
 <div class="moods">{moods}</div>
</section>
<section class="sec wrap" style="padding-top:0"><a class="finder-cta rv" href="{url(lang, 'pages/finder')}"><span class="finder-cta__star">{ICON['spark']}</span><span><small class="eyebrow">{t['quiz_eyebrow']}</small><b class="display">{t['quiz_title']}</b></span><span class="btn btn--gold">{t['finder']}</span></a></section>
<section class="sec wrap seen" data-seen="" hidden style="padding-top:0"><div class="sec-head"><h2 class="display h2">{t['seen_title']}</h2></div><div class="rail" data-seen-rail></div></section>
<section class="wrap"><a class="band rv" href="https://wa.me/{WA}">{pic('story-sand', '', sizes='100vw')}<div><p class="eyebrow" style="color:#fff">{'هدايا' if lang == 'ar' else 'Gifts'}</p><h2 class="display h2">{t['band_title']}</h2><p style="max-width:460px;margin:14px auto 26px;opacity:.9">{t['band_p']}</p><span class="btn btn--gold">{ICON['wa']} {t['band_cta']}</span></div></a></section>
<section class="sec wrap">
 <div class="sec-head"><div><p class="eyebrow">{t['tiles']['accessories'][0]}</p><h2 class="display h2">{t['tiles']['accessories'][1]}</h2></div><a class="link-arrow" href="{url(lang, 'collections/accessories')}">{t['view_all']} {ICON['arrow']}</a></div>
 <div class="rail">{''.join(card(p, lang) for p in acc)}</div>
</section>
<section class="sec wrap" style="padding-top:0">
 <div class="sec-head"><div><p class="eyebrow">{t['rev_eyebrow']}</p><h2 class="display h2">{t['rev_title']}</h2></div><a class="link-arrow" href="https://www.google.com/maps/place/?q=place_id:ChIJV5oBvJM9WBQR021IH4cP5xE" rel="noopener">★ 4.8 · 25 {'تقييم على Google' if lang == 'ar' else 'Google reviews'}</a></div>
 <div class="rail rail--rev">{revs}</div>
</section>
<section class="sec wrap" style="padding-top:0">
 <div class="sec-head"><div><p class="eyebrow">{t['branches_eyebrow']}</p><h2 class="display h2">{t['branches_title']}</h2></div></div>
 <div class="branches">{brs}</div>
</section>'''
    ld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'Twinkle Perfume', 'url': A.base, 'logo': A.base + '/assets/logo/twinkle-favicon-512.png',
          'sameAs': ['https://www.instagram.com/twinkleperfume/', 'https://www.facebook.com/twinkle.perfumes', 'https://www.tiktok.com/@twinkleperfumes']}
    title = 'Twinkle Perfume | عطور مستوحاة من أشهر البراندات' if lang == 'ar' else 'Twinkle Perfume | Perfumes inspired by big brands, made in Egypt'
    write(url(lang), layout(lang, '', title, t['hero_p'], body, 'page-home', f'<script type="application/ld+json">{json.dumps(ld)}</script>', solid=False))


def collection(lang, c):
    t = T[lang]
    items = in_cat(c)
    for i, p in enumerate(items):
        p['_o'] = i
    name, sub = t['col'][c]
    chips = f'<button class="chip" data-fam="all" aria-pressed="true">{t["filters_all"]}</button>' + ''.join(f'<button class="chip" data-fam="{k}" aria-pressed="false">{v}</button>' for k, v in t['fam']) if c != 'accessories' else ''
    sort = '<select id="sort" aria-label="sort">' + ''.join(f'<option value="{k}">{v}</option>' for k, v in t['sort']) + '</select>'
    body = f'''<section class="col-hero">{pic(COL_IMG.get(c, 'cat-best'), name, eager=True)}<div class="wrap"><p class="eyebrow" style="color:#fff">Twinkle · {len(items)} {t['products']}</p><h1 class="display h1" style="font-size:clamp(44px,6vw,90px)">{name}</h1><p style="max-width:520px;opacity:.9">{sub}</p></div></section>
<div class="toolbar"><div class="wrap toolbar__in">{chips}<span class="count"><span id="count">{len(items)}</span> {t['products']}</span>{sort}</div></div>
<section class="wrap"><div class="grid" id="pgrid">{''.join(card(p, lang, i < 4) for i, p in enumerate(items))}</div></section>
<script>(()=>{{const f=new URLSearchParams(location.search).get('f');if(f)addEventListener('DOMContentLoaded',()=>{{const b=document.querySelector('[data-fam="'+f+'"]');b&&b.click()}})}})()</script>'''
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': A.base + url(lang, 'products/' + p['slug'])} for i, p in enumerate(items[:50])]}
    write(url(lang, 'collections/' + c), layout(lang, 'collections/' + c, f'{name} | Twinkle Perfume', sub, body, 'page-col', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'))


def section_html(s, lang):
    tl = s['title'].lower()
    if s['kind'] == 'table' and len(s['rows']) <= 4 and all(len(r) == 2 for r in s['rows']):
        return f'<dl class="pyramid">{"".join(f"<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>" for a, b in s["rows"])}</dl>'
    if s['kind'] == 'bars':
        seasons = {'winter': '❄', 'spring': '✿', 'summer': '☀', 'fall': '❧', 'day': '◐', 'night': '☾', 'شتا': '❄', 'الشتاء': '❄', 'ربيع': '✿', 'الربيع': '✿', 'صيف': '☀', 'الصيف': '☀', 'خريف': '❧', 'الخريف': '❧', 'نهار': '◐', 'النهار': '◐', 'بالليل': '☾', 'ليل': '☾', 'الليل': '☾'}
        if any(r[0].strip().lower() in seasons for r in s['rows']):
            return '<div class="wear">' + ''.join(f'<div><span class="ring" style="--v:{v}" data-i="{seasons.get(n.strip().lower(), "•")}"></span>{E(n)}</div>' for n, v in s['rows']) + '</div>'
        return '<div class="accords">' + ''.join(f'<div class="accord">{E(n)}<span style="--v:{v}%"></span></div>' for n, v in s['rows']) + '</div>'
    if s['items']:
        return '<ul>' + ''.join(f'<li>{E(i)}</li>' for i in s['items']) + '</ul>'
    if s['rows']:
        return '<dl class="pyramid">' + ''.join(f'<div><dt>{E(r[0])}</dt><dd>{E(" · ".join(r[1:]))}</dd></div>' for r in s['rows']) + '</dl>'
    return ''.join(f'<p>{E(x)}</p>' for x in s['paras'])


def product(lang, p, rel):
    t = T[lang]
    eb, name, brand = display_name(p, lang)
    blk = (p.get('ar') if lang == 'ar' else p.get('en')) or p.get('en') or {}
    intro = blk.get('intro') or ''
    secs = blk.get('sections') or []
    first = secs[0] if secs else None
    notes_html = ''
    rest = secs
    if first and first['kind'] == 'table':
        notes_html = f'<p class="opt-label">{E(first["title"])}</p>' + section_html(first, lang)
        rest = secs[1:]
    acc_html = ''.join(f'<details class="acc-sec"{" open" if i < 2 else ""}><summary>{E(s["title"])}</summary><div class="body">{section_html(s, lang)}</div></details>' for i, s in enumerate(rest))
    types = []
    for s in p['sizes']:
        if s['type'] not in types:
            types.append(s['type'])
    types = sorted(types, key=lambda x: 0 if x == 'Perfume' else 1)
    shop_url = f'{A.shop}/products/{p["slug"]}'
    pdata = {'types': types or ['Perfume'], 'sizes': sorted(p['sizes'], key=lambda s: int(re.sub(r'\D', '', s['size']) or 0)), 'shop': shop_url, 'wa': WA, 'name': p['name']}
    seg = ''
    if len(types) > 1:
        seg = f'<p class="opt-label">{t["type"]}</p><div class="seg">' + ''.join(f'<button data-type="{ty}" aria-pressed="{str(i == 0).lower()}">{t["perfume"] if ty == "Perfume" else t["oil"] if ty == "Oil" else ty}</button>' for i, ty in enumerate(types)) + '</div>'
    sizes = f'<p class="opt-label"><span>{t["size"]}</span></p><div class="sizes" id="sizes"></div>' if p['sizes'] else ''
    imgs = [img_src(p, 960)] + [i for i in p['images'] if i != p['thumb']]
    thumbs = '<div class="gallery__thumbs">' + ''.join(f'<button data-src="{i}" aria-current="{str(k == 0).lower()}"><img src="{i}" alt="" loading="lazy" width="76" height="76"></button>' for k, i in enumerate(imgs)) + '</div>' if len(imgs) > 1 else ''
    cat0 = next((c for c in p['cats'] if c in t['col'] and c != 'best-sellers'), None)
    crumbs = f'<nav class="crumbs"><a href="{url(lang)}">{t["home"]}</a>/' + (f'<a href="{url(lang, "collections/" + cat0)}">{t["col"][cat0][0]}</a>/' if cat0 else '') + f'<span>{E(name)}</span></nav>'
    big_img = img_src(p, 960)
    first_price = p['from']
    body = f'''<div class="wrap"><div class="pdp">
 <div class="gallery"><div class="gallery__main"><img src="{big_img}" alt="{E(p['name'])}" width="960" height="960" fetchpriority="high"></div>{thumbs}</div>
 <div>
  {crumbs}
  <p class="eyebrow" style="margin-top:22px">{E(eb)}</p>
  <h1 class="pdp__title">{E(name)}</h1>
  <div class="pdp__tools"><button class="pill-btn" type="button" data-fav="{p['slug']}" aria-pressed="false">{ICON['fav']} <span>{t['fav_title']}</span></button><button class="pill-btn" type="button" data-share>{ICON['share']} <span>{t['share']}</span></button></div>
  <div class="pdp__price"><span id="price">{price(lang, first_price)}</span></div>
  {seg}{sizes}
  <div class="buy"><a class="btn btn--gold" data-buy href="{shop_url}">{ICON['bag']} <span id="buylabel">{t['buy']}</span></a><a class="wa" id="wa" href="https://wa.me/{WA}" aria-label="{t['wa']}">{ICON['wa']}</a></div>
  <div class="perks"><div>{ICON['cash']}{t['perks'][0]}</div><div>{ICON['truck']}{t['perks'][1]}</div><div>{ICON['store']}{t['perks'][2]}</div></div>
  <p class="intro">{E(intro)}</p>
  {notes_html}
  <div style="margin-top:20px">{acc_html}</div>
 </div>
</div></div>
<section class="sec wrap"><div class="sec-head"><h2 class="display h2">{t['related']}</h2></div><div class="rail">{''.join(card(r, lang) for r in rel)}</div></section>
<section class="sec wrap seen" data-seen="{p['slug']}" hidden><div class="sec-head"><h2 class="display h2">{t['seen_title']}</h2></div><div class="rail" data-seen-rail></div></section>
<div class="buybar"><div style="font-size:14px"><b id="bbname">{E(name)}</b></div><a class="btn btn--gold" data-buy href="{shop_url}">{t['buy']}</a></div>
<script type="application/json" id="pdata">{json.dumps(pdata, ensure_ascii=False)}</script>'''
    prices = [s['price'] for s in p['sizes']] or [p['from']]
    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'], 'image': [(A.base + i if i.startswith('/') else i) for i in imgs], 'description': intro[:300], 'brand': {'@type': 'Brand', 'name': 'Twinkle Perfume'},
          'sku': p['id'], 'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'EGP', 'lowPrice': min(prices), 'highPrice': max(prices), 'offerCount': len(prices), 'availability': 'https://schema.org/InStock', 'url': A.base + url(lang, 'products/' + p['slug'])}}
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': t['home'], 'item': A.base + url(lang)}] + ([{'@type': 'ListItem', 'position': 2, 'name': t['col'][cat0][0], 'item': A.base + url(lang, 'collections/' + cat0)}] if cat0 else [])}
    if lang == 'ar':
        title = f'{name} – {t["inspired"]} {brand} | Twinkle' if brand else f'{name} | Twinkle'
    else:
        title = f'{p["name"]} | Twinkle Perfume'
    desc = (intro or p.get('meta') or '')[:155]
    head = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>'
    write(url(lang, 'products/' + p['slug']), layout(lang, 'products/' + p['slug'], title, desc, body, 'page-pdp', head, og_img=p['thumb']))


def about(lang):
    t = T[lang]
    body = f'''<section class="col-hero">{pic('story-sand', '', eager=True)}<div class="wrap"><p class="eyebrow" style="color:#fff">Twinkle Perfume</p><h1 class="display h1" style="font-size:clamp(44px,6vw,90px)">{t['about_title']}</h1></div></section>
<section class="sec wrap"><div class="split"><div class="prose rv"><h2 class="display h2">{t['story_title']}</h2><p>{t['story_p']}</p><div class="stats">{''.join(f'<div><b data-count="{a}">{a}</b><small>{b}</small></div>' for a, b in t['stats'])}</div></div><div class="split__img rv">{pic('bottle-black', '')}</div></div></section>
<section class="sec wrap" style="padding-top:0"><div class="sec-head"><div><p class="eyebrow">{t['branches_eyebrow']}</p><h2 class="display h2">{t['branches_title']}</h2></div></div><div class="branches">{branches_html(lang)}</div></section>'''
    write(url(lang, 'pages/about'), layout(lang, 'pages/about', f'{t["about_title"]} | Twinkle Perfume', t['story_p'][:155], body, 'page-about'))


def finder(lang):
    t = T[lang]
    qs = ''.join(f'<fieldset class="q" data-q="{i}"{"" if i == 0 else " hidden"}><legend class="display">{q}</legend><div class="q__opts">'
                 + ''.join(f'<button type="button" class="q__opt" data-v="{v}">{lab}</button>' for v, lab in opts) + '</div></fieldset>' for i, (q, opts) in enumerate(t['quiz']))
    body = f'''<section class="quiz wrap"><div class="quiz__bg" aria-hidden="true"><i></i><i></i></div>
 <p class="eyebrow">{t['quiz_eyebrow']}</p><h1 class="display h1 quiz__title">{t['quiz_title']}</h1>
 <div class="quiz__bar"><i></i></div><p class="quiz__step"><span id="qn">1</span> / {len(t['quiz'])}</p>
 <form class="quiz__form" onsubmit="return false">{qs}<button type="button" class="link-arrow quiz__back" hidden>{t['back']}</button></form>
 <div class="quiz__res" hidden><h2 class="display h2">{t['quiz_res']}</h2><div class="grid" id="qres"></div>
 <p style="display:flex;gap:12px;flex-wrap:wrap;margin-top:28px"><button type="button" class="btn btn--ghost" data-q-again>{t['quiz_again']}</button><a class="btn" id="qwa" href="https://wa.me/{WA}">{ICON['wa']} {t['quiz_wa']}</a></p></div>
</section>'''
    write(url(lang, 'pages/finder'), layout(lang, 'pages/finder', f'{t["finder"]} | Twinkle Perfume', t['quiz_title'], body, 'page-finder'))


def favorites(lang):
    t = T[lang]
    body = f'''<section class="sec wrap favs"><p class="eyebrow">Twinkle</p><h1 class="display h1">{t['fav_title']}</h1>
 <p class="muted favs__empty" hidden>{t['fav_empty']}</p><div class="grid" id="favgrid" style="margin-top:34px"></div>
 <p style="margin-top:28px"><a class="btn" id="favwa" href="https://wa.me/{WA}" hidden>{ICON['wa']} {t['fav_wa']}</a></p></section>'''
    write(url(lang, 'pages/favorites'), layout(lang, 'pages/favorites', f'{t["fav_title"]} | Twinkle Perfume', t['fav_title'], body.replace('<section', '<section data-noindex', 1), 'page-favs'))


def search_index(lang):
    out = []
    for p in P:
        eb, name, brand = display_name(p, lang)
        k = ' '.join([p['name'], p.get('inspired_en', ''), p.get('inspired_ar', ''), (p.get('ar') or {}).get('title', ''), p.get('name_ar', ''), ' '.join(p['cats'])])
        p60 = next((x['price'] for x in p['sizes'] if x['type'] == 'Perfume' and x['size'] == '60ML'), p['from'] or 0)
        out.append({'u': url(lang, 'products/' + p['slug']), 'n': name, 'i': eb, 't': img_src(p), 'p': price(lang, p['from']), 'k': k,
                    's': p['slug'], 'f': families(p), 'c': ' '.join(p['cats']), 'v': p60, 'b': int('best-sellers' in p['cats'])})
    write(url(lang) + 'search.json', json.dumps(out, ensure_ascii=False, separators=(',', ':')))


def main():
    if os.path.isdir(OUT):
        for x in os.listdir(OUT):
            if x not in ('assets', 'p'):
                fp = os.path.join(OUT, x)
                shutil.rmtree(fp) if os.path.isdir(fp) else os.remove(fp)
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    static = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')
    if os.path.isdir(static):  # images, logos and product thumbs kept in the repo
        shutil.copytree(static, OUT, dirs_exist_ok=True)
    for f in ('styles.css', 'app.js'):
        shutil.copy(os.path.join(SRC, f), os.path.join(OUT, 'assets', f))
    os.makedirs(os.path.join(OUT, 'assets', 'fonts'), exist_ok=True)
    for f in os.listdir(os.path.join(SRC, 'fonts')):
        if f.endswith('.woff2'):
            shutil.copy(os.path.join(SRC, 'fonts', f), os.path.join(OUT, 'assets', 'fonts', f))
    shutil.copy(os.path.join(SRC, 'fonts', 'fonts.css'), os.path.join(OUT, 'assets', 'fonts.css'))
    if ROOT:
        for f in ('fonts.css', 'styles.css'):
            fp = os.path.join(OUT, 'assets', f)
            css = rooted(open(fp).read(), f)
            open(fp, 'w').write(css)
    urls = []
    for lang in ('ar', 'en'):
        home(lang); urls.append(url(lang))
        for c in ('women', 'men', 'unisex', 'oils', 'best-sellers', 'accessories'):
            collection(lang, c); urls.append(url(lang, 'collections/' + c))
        about(lang); urls.append(url(lang, 'pages/about'))
        finder(lang); urls.append(url(lang, 'pages/finder'))
        favorites(lang)
        for p in P:
            same = [x for x in P if x['id'] != p['id'] and set(x['cats']) & (set(p['cats']) - {'oils', 'best-sellers'})]
            i = P.index(p)
            rel = (same[i % max(1, len(same)):] + same)[:8]
            product(lang, p, rel); urls.append(url(lang, 'products/' + p['slug']))
        search_index(lang)
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{A.base}{u}</loc><lastmod>{today}</lastmod></url>' for u in urls) + '</urlset>'
    write('sitemap.xml', sm)
    write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {A.base}/sitemap.xml\n')
    # Cloudflare Pages: old non-trailing-slash product URLs keep working; checkout paths go to the shop
    open(os.path.join(OUT, '_redirects'), 'w').write(f'/cart {A.shop}/cart 302\n/checkout {A.shop}/checkout 302\n/wishlist {A.shop}/wishlist 302\n' + ''.join(f'/pages/{x} {A.shop}/pages/{x} 302\n' for x in ('privacy-policy','terms-and-conditions','refund-policy','shipping-policy','contact')) + '')
    open(os.path.join(OUT, '_headers'), 'w').write('/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
    # Hosts without _redirects (GitHub Pages): tiny refresh pages keep old EasyOrder links alive
    stubs = {'collections/Women-Perfumes': url('ar', 'collections/women'), 'collections/Men-Perfumes': url('ar', 'collections/men'),
             'en/collections/Women-Perfumes': url('en', 'collections/women'), 'en/collections/Men-Perfumes': url('en', 'collections/men'),
             'cart': A.shop + '/cart', 'checkout': A.shop + '/checkout', 'wishlist': A.shop + '/wishlist'}
    stubs.update({'pages/' + x: A.shop + '/pages/' + x for x in ('privacy-policy', 'terms-and-conditions', 'refund-policy', 'shipping-policy', 'contact')})
    for src, dst in stubs.items():
        write(src, f'<!doctype html><meta charset="utf-8"><title>Twinkle</title><link rel="canonical" href="{dst}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url={dst}"><a href="{dst}">Twinkle</a>')
    open(os.path.join(OUT, '_redirects'), 'a').write('/collections/Women-Perfumes /collections/women/ 301\n/collections/Men-Perfumes /collections/men/ 301\n/en/collections/Women-Perfumes /en/collections/women/ 301\n/en/collections/Men-Perfumes /en/collections/men/ 301\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    body404 = f'<section class="wrap" style="min-height:60vh;display:grid;place-content:center;text-align:center;gap:18px;padding-top:120px"><p class="eyebrow">404</p><h1 class="h1">الصفحة دي مش موجودة</h1><p class="muted">This page does not exist.</p><p><a class="btn" href="{url("ar")}">الرئيسية</a> <a class="btn btn--ghost" href="{url("en")}">Home</a></p></section>'
    open(os.path.join(OUT, '404.html'), 'w').write(rooted(layout('ar', '404/', 'الصفحة مش موجودة | Twinkle', '', body404), '404.html'))
    print(len(urls), 'pages built')


main()
