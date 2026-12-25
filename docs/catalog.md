# Scales and catalogs / المقاييس والقوائم

Built from `data/method.yaml` by `tools/build.py`. Do not edit by hand.

## Likelihood / الاحتمالية

| Score | Likelihood | الاحتمالية | Guide |
|---:|---|---|---|
| 1 | Rare | نادر | Not expected in 10+ years; needs rare skills and inside access |
| 2 | Unlikely | غير مرجّح | Could happen in 5-10 years; several barriers in the way |
| 3 | Possible | ممكن | Could happen in 1-5 years; seen at similar sites |
| 4 | Likely | مرجّح | Expected within a year; easy path or known weakness |
| 5 | Almost certain | شبه مؤكد | Expected within months, or already seen here |

## Consequence / الأثر

Score each category; the worst one counts. قيّم كل فئة، والأسوأ هو المعتمد.

| Score | Health and safety<br>الصحة والسلامة | Environment<br>البيئة | Production or service<br>الإنتاج أو الخدمة | Financial (SAR)<br>مالي (ريال) | Regulatory and reputation<br>التنظيم والسمعة |
|---:|---|---|---|---|---|
| 1 Negligible / ضئيل | No injury<br>لا إصابات | No impact<br>لا أثر | No interruption<br>لا انقطاع | Under 100 thousand<br>أقل من 100 ألف | None<br>لا شيء |
| 2 Minor / بسيط | First aid<br>إسعافات أولية | Small spill inside the site<br>تسرب بسيط داخل الموقع | Under 1 hour, no customer notices<br>أقل من ساعة دون أن يلاحظ العملاء | 100 thousand to 1 million<br>من 100 ألف إلى مليون | Internal attention only<br>اهتمام داخلي فقط |
| 3 Moderate / متوسط | Lost-time injury<br>إصابة مع انقطاع عن العمل | Release that must be reported<br>تسرب يجب الإبلاغ عنه | 1-8 hours or one district affected<br>من ساعة إلى 8 ساعات أو حي واحد متأثر | 1 to 10 million<br>من مليون إلى 10 ملايين | Regulator asks questions; local news<br>استفسار من الجهة التنظيمية؛ خبر محلي |
| 4 Major / كبير | Serious injury or several injured<br>إصابة بليغة أو عدة مصابين | Release outside the site, clean-up needed<br>تسرب خارج الموقع يحتاج معالجة | 8-48 hours or a whole city affected<br>من 8 إلى 48 ساعة أو مدينة كاملة متأثرة | 10 to 50 million<br>من 10 إلى 50 مليون | Formal violation or national news<br>مخالفة رسمية أو خبر على مستوى المملكة |
| 5 Catastrophic / كارثي | Fatality or harm to the public<br>وفاة أو ضرر على العامة | Major, long-term damage<br>ضرر كبير طويل الأمد | Over 48 hours or a region affected<br>أكثر من 48 ساعة أو منطقة كاملة متأثرة | Over 50 million<br>أكثر من 50 مليون | Licence at risk or international news<br>خطر على الترخيص أو خبر دولي |

## Risk levels / مستويات المخاطر

| Score | Level | المستوى |
|---|---|---|
| 1-4 | Low | منخفض |
| 5-9 | Medium | متوسط |
| 10-16 | High | مرتفع |
| 17-25 | Critical | حرج |

Default tolerable risk score: **6** (management changes it on sheet 3).

## Security levels / مستويات الأمان

| SL | Protects against | يحمي من |
|---:|---|---|
| 0 | No special protection needed | لا حاجة لحماية خاصة |
| 1 | Protects against mistakes and casual misuse | يحمي من الأخطاء وسوء الاستخدام غير المقصود |
| 2 | Protects against a deliberate attacker with simple tools, general IT skills and little motivation | يحمي من مهاجم متعمّد بأدوات بسيطة ومهارات تقنية عامة ودافع محدود |
| 3 | Protects against a skilled attacker with OT knowledge, good tools and real motivation (for example a criminal group) | يحمي من مهاجم ماهر يعرف أنظمة التحكم ولديه أدوات جيدة ودافع حقيقي (مثل عصابة إجرامية) |
| 4 | Protects against an attacker with large resources, deep OT knowledge and strong motivation (for example a state-backed group) | يحمي من مهاجم بموارد كبيرة ومعرفة عميقة بأنظمة التحكم ودافع قوي (مثل مجموعة مدعومة من دولة) |

## Suggested SL-T / المستوى المقترح

Suggested SL-T = attacker level (1-4), capped by consequence. This is this kit's starting point for the discussion, not a rule of IEC 62443. The team writes the final value and the reason.

| Consequence | Highest suggested SL-T |
|---:|---:|
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 3 |
| 5 | 4 |

## Foundational requirements / المتطلبات الأساسية

| FR | Name | الاسم | In one question |
|---|---|---|---|
| FR1 | Identification and authentication control | التحقق من الهوية | Who are you? |
| FR2 | Use control | التحكم في الصلاحيات | What may you do? |
| FR3 | System integrity | سلامة النظام | Has anything been changed? |
| FR4 | Data confidentiality | سرية البيانات | Who can read the data? |
| FR5 | Restricted data flow | تقييد تدفق البيانات | Where can traffic go? |
| FR6 | Timely response to events | الاستجابة في الوقت المناسب | Will we notice and react? |
| FR7 | Resource availability | توفر الموارد | Will it keep running? |

## Threat scenarios / سيناريوهات التهديد

| ID | Threat | التهديد | Typical attacker |
|---|---|---|---:|
| T01 | Ransomware spreads from the corporate network into OT | انتشار برنامج فدية من شبكة الشركة إلى شبكة التحكم | 3 |
| T02 | Attacker uses vendor remote access to reach controllers | مهاجم يستغل الوصول عن بعد للمورّد للوصول إلى المتحكمات | 3 |
| T03 | Unauthorised change of PLC logic or set-points | تعديل غير مصرّح لبرنامج المتحكم أو قيم الضبط | 3 |
| T04 | Unauthenticated control commands sent over the network (for example Modbus writes) | إرسال أوامر تحكم عبر الشبكة دون تحقق (مثل أوامر الكتابة في Modbus) | 2 |
| T05 | Malware brought in on a USB stick or laptop | برنامج خبيث يدخل عبر ذاكرة USB أو حاسب محمول | 2 |
| T06 | HMI or server taken over through an unpatched weakness | السيطرة على شاشة التشغيل أو خادم عبر ثغرة غير مُرقّعة | 2 |
| T07 | Remote site device (RTU) reached over the cellular or radio link | الوصول إلى جهاز موقع بعيد (RTU) عبر الاتصال الخلوي أو اللاسلكي | 3 |
| T08 | Default or shared passwords used to log in | الدخول بكلمات مرور افتراضية أو مشتركة | 2 |
| T09 | Safety system (SIS) tampered with or bypassed | العبث بنظام السلامة (SIS) أو تجاوزه | 4 |
| T10 | Network flood or failure stops control traffic | إغراق الشبكة أو تعطلها يوقف اتصالات التحكم | 1 |
| T11 | Mistake by staff or a contractor during a change | خطأ من موظف أو مقاول أثناء تغيير | 1 |
| T12 | Theft of process data or drawings | سرقة بيانات العمليات أو المخططات | 3 |
| T13 | Physical access to an unlocked cabinet or remote site | دخول فعلي إلى خزانة غير مقفلة أو موقع بعيد | 2 |
| T14 | Malicious or faulty software or firmware from the supply chain | برنامج أو برنامج ثابت خبيث أو معيب من سلسلة الإمداد | 4 |
| T15 | Loss of backups means a long recovery after an attack | فقدان النسخ الاحتياطية يطيل التعافي بعد الهجوم | 2 |

## Countermeasures / الضوابط

| ID | FR | Countermeasure | الضابط | 62443-3-3 SR | OTCC |
|---|---|---|---|---|---|
| CM01 | FR1 | Personal accounts for every user, no shared or default passwords | حساب شخصي لكل مستخدم، دون كلمات مرور مشتركة أو افتراضية | SR 1.1, SR 1.5 | 2-2-1 |
| CM02 | FR1 | Multi-factor login for all remote access | تحقق متعدد العناصر لكل وصول عن بعد | SR 1.1 RE 2, SR 1.13 | 2-2-1-7 |
| CM03 | FR2 | Role-based permissions: operators cannot change logic | صلاحيات حسب الدور: المشغّل لا يستطيع تعديل البرامج | SR 2.1 | 2-2-1 |
| CM04 | FR2 | Control USB ports and portable code (allow-list, scanning kiosk) | ضبط منافذ USB والبرامج المحمولة (قائمة سماح، محطة فحص) | SR 2.3, SR 2.4 | 2-5-1 |
| CM05 | FR2 | Vendor remote access only through a jump host, approved per session and recorded | وصول المورّد عن بعد عبر خادم وسيط فقط، بموافقة لكل جلسة وتسجيل لها | SR 2.6, SR 1.13 | 2-2-1-7 |
| CM06 | FR3 | Application allow-listing or anti-malware on HMIs and servers | قوائم السماح للبرامج أو مضاد البرمجيات الخبيثة على الشاشات والخوادم | SR 3.2 | 2-3-1-1 |
| CM07 | FR3 | Detect PLC logic changes (compare against a saved golden copy) | اكتشاف تغيّر برامج المتحكمات (مقارنة بنسخة مرجعية محفوظة) | SR 3.4 | 1-5-3 |
| CM08 | FR3 | Patch and harden HMIs and servers after vendor approval | ترقيع الشاشات والخوادم وتقويتها بعد موافقة المورّد | SR 7.6, SR 7.7 | 2-3-1-3 |
| CM09 | FR3 | Keep the safety system key switch in run mode and alarm on change | إبقاء مفتاح نظام السلامة على وضع التشغيل مع إنذار عند تغييره | SR 2.1, SR 3.4 | 2-3-1-5 |
| CM10 | FR4 | Encrypt remote links (VPN) and protect drawings and backups | تشفير الاتصالات البعيدة وحماية المخططات والنسخ الاحتياطية | SR 4.1, SR 3.1 | 2-7-1 |
| CM11 | FR5 | Firewall between corporate network and OT, with an OT DMZ | جدار ناري بين شبكة الشركة والتقنية التشغيلية مع منطقة منزوعة السلاح | SR 5.1 | 2-4-1-1 |
| CM12 | FR5 | Segment control zones and allow only listed traffic between them | تقسيم مناطق التحكم والسماح فقط بالاتصالات المحددة بينها | SR 5.1, SR 5.2 | 2-4-1-6 |
| CM13 | FR5 | Separate the safety system network; read-only link to control | فصل شبكة نظام السلامة؛ اتصال قراءة فقط مع التحكم | SR 5.1 RE 1 | 2-4-1-3 |
| CM14 | FR5 | Private APN and VPN for remote sites; no public IP addresses | شبكة اتصال خلوي خاصة وVPN للمواقع البعيدة؛ دون عناوين عامة | SR 5.2 | 2-4-1 |
| CM15 | FR6 | OT network monitoring (passive sensor) watched by the SOC | مراقبة شبكة التحكم (حساس سلبي) يتابعها مركز العمليات الأمنية | SR 6.1, SR 6.2 | 2-11-1 |
| CM16 | FR6 | Collect logs from firewalls, jump host, HMIs and servers | جمع السجلات من الجدران النارية والخادم الوسيط والشاشات والخوادم | SR 2.8, SR 6.1 | 2-11-1 |
| CM17 | FR7 | Offline, tested backups of PLC programs, HMIs and servers | نسخ احتياطية غير متصلة ومختبرة للمتحكمات والشاشات والخوادم | SR 7.3, SR 7.4 | 2-8-1 |
| CM18 | FR7 | Limit network load and disable unused services and ports | تحديد حمل الشبكة وإيقاف الخدمات والمنافذ غير المستخدمة | SR 7.1, SR 7.7 | 2-3-1-4 |
| CM19 | FR7 | Manual fallback procedure that operators have practised | إجراء تشغيل يدوي بديل تدرّب عليه المشغّلون | SR 7.4 | 3-1-1-1 |
| CM20 | FR3 | Check software and firmware integrity before installing | التحقق من سلامة البرامج والبرامج الثابتة قبل تثبيتها | SR 3.4 | 1-5-3-3 |
| CM21 | FR2 | Formal change control and testing before changes go live | إدارة تغيير رسمية واختبار قبل تطبيق التغيير | - | 1-5-2 |
| CM22 | FR2 | Locks, alarms and CCTV on cabinets and remote sites | أقفال وإنذارات وكاميرات على الخزائن والمواقع البعيدة | - | 2-13-1 |

SR numbers are identifiers only. Read IEC 62443-3-3 for the requirement text. OTCC titles are paraphrased; the official NCA Arabic text is binding.
