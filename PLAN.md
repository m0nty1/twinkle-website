# خطة موقع Twinkle الجديد

## الفكرة
- **www.twinkle-eg.com** = الموقع الجديد (تصميم + محتوى + كل صفحات المنتجات)، ملفات ثابتة على GitHub، متنشرة على **Cloudflare Pages** (مجاني، والـ DNS أصلاً على Cloudflare، وأسرع حاجة في مصر والخليج).
- **shop.twinkle-eg.com** = EasyOrder للسلة والدفع بس. زرار "اطلب دلوقتي" في أي منتج بيودّي على `shop.twinkle-eg.com/products/<نفس الاسم>`.
- الأسعار والمنتجات بتتسحب من EasyOrder API (قراءة بس) وبيتعمل build أوتوماتيك كل كام ساعة بـ GitHub Actions، فأي تعديل سعر في EasyOrder يظهر لوحده.

## خريطة الموقع
- `/` الرئيسية بالعربي (RTL) و `/en/` بالإنجليزي
- `/collections/women | men | unisex | oils | best-sellers | accessories`
- `/products/<slug>` لكل منتج (460 منتج ظاهر) + نسخة `/en/products/<slug>`
- `/pages/about` حكايتنا. الشحن والاسترجاع والتواصل بتروح للشوب.
- بحث فوري (عربي/إنجليزي/اسم البرند الأصلي) من غير سيرفر.

## SEO (من غير ما نخسر ترتيب جوجل)
- **نفس الروابط بالظبط** اللي على EasyOrder (`/products/...` و `/collections/...`) فمفيش redirects ولا لينك هيقع، حتى لينكات الإعلانات وحملة الواتساب.
- إنجليزي حقيقي في صفحات منفصلة + hreflang (دلوقتي جوجل شايف العربي بس لأن الزرار JavaScript).
- Product + Breadcrumb + Organization schema، sitemap جديد، canonical.
- على الشوب: نحط canonical يشاور على www وnoindex عشان جوجل ميشوفش نسختين (من head code في EasyOrder).
- apex `twinkle-eg.com` يعمل 301 لـ www (حل مشكلة الشهادة القديمة).

## خطوات الإطلاق (محتاجة موافقتك قبل كل خطوة)
1. تعمل repo خاص على GitHub (مثلاً `twinkle-website`) أو توافق إني أعمله.
2. نربطه بـ Cloudflare Pages وننشره على رابط تجريبي `twinkle-website.pages.dev` تجربه براحتك.
3. في EasyOrder: نضيف الدومين `shop.twinkle-eg.com` في إعدادات الدومين، وفي Cloudflare نعمل CNAME `shop` → `cname.easy-orders.net` (DNS only). نستنى الشهادة تشتغل ونجرب طلب.
4. ننقل `www` على Cloudflare Pages. (EasyOrder بيفضل شغال على shop طول الوقت، فمفيش وقت وقوف.)
5. نحدّث Meta Pixel (يشتغل على الدومينين)، الكتالوج، Search Console، والـ sitemap.
- رجوع للقديم في دقيقة: نرجّع CNAME الـ www لـ EasyOrder.

## أسئلة مفتوحة
- اختار الاتجاه: Noir / Ivory / Pop (أو مزيج).
- نتأكد إن EasyOrder بيقبل subdomain كدومين للمتجر (هسأل/أجرب من الداشبورد لما توافق).
- الدفع عند الاستلام وشحن 1-3 أيام: كتبتهم في الصفحة، أكدهم.
- عناوين الفروع بالظبط + رقم الواتساب الرسمي (استخدمت 01112311525).
- الكلام في "حكايتنا" (أيمن وعلي) ينفع يتنشر كده؟
