# Finished example: Sample Water Treatment Plant / مثال مكتمل: محطة معالجة المياه النموذجية

> **Made-up facility.** Names, numbers, costs and findings are invented to show what the finished files look like. منشأة افتراضية: كل الأسماء والأرقام والتكاليف للتوضيح فقط.

Treats 200,000 m³ of water a day for about 600,000 people, with six unmanned remote reservoirs. تعالج 200 ألف متر مكعب من المياه يومياً لنحو 600 ألف نسمة، ولها ستة خزانات بعيدة غير مأهولة.

## The files / الملفات

| File | What it is |
|---|---|
| [OT-Risk-Assessment-example.xlsx](OT-Risk-Assessment-example.xlsx) | The filled workbook (all 17 sheets) / ملف التقييم مكتملاً |
| [management-report-ar.docx](management-report-ar.docx) | Management report in Arabic / تقرير الإدارة بالعربي |
| [management-report-en.docx](management-report-en.docx) | Management report in English |
| [risk-acceptance-RA-01-ar.docx](risk-acceptance-RA-01-ar.docx), [-en](risk-acceptance-RA-01-en.docx) | Acceptance form for the one risk left above the line / نموذج قبول الخطر المتبقي |
| [zone-requirements-ar.docx](zone-requirements-ar.docx), [-en](zone-requirements-en.docx) | Requirements for each zone, for projects and suppliers / متطلبات كل منطقة |

## Results / النتائج

7 zones, 15 risk scenarios, tolerable risk score 6. 7 مناطق و15 سيناريو، وحد المخاطر المقبولة 6.

| Level / المستوى | Today / اليوم | After the plan / بعد الخطة |
|---|---:|---:|
| Critical / حرج | 1 | 0 |
| High / مرتفع | 11 | 0 |
| Medium / متوسط | 3 | 12 |
| Low / منخفض | 0 | 3 |

After the plan **1 risk** (R05) stays above the tolerable score and has a signed-acceptance form. The plan has 15 actions with a rough cost of **SAR 3,030,000**.

بعد الخطة يبقى **1 خطر** فوق الحد المقبول وله نموذج قبول. وتضم الخطة 15 إجراءً بتكلفة تقديرية **3,030,000 ريال**.

![Heat maps before and after](images/heatmaps-en.png)

## Zones and target security levels / المناطق ومستويات الأمان المستهدفة

![Zones and conduits](images/zones-en.png)

| Zone | Initial risk | Risks | Suggested SL-T | Final SL-T | Biggest gap |
|---|---:|---:|---:|---:|---:|
| Z1 OT DMZ / المنطقة منزوعة السلاح | 12 | 2 | 3 | 3 | 2 |
| Z2 Supervisory / الإشراف | 16 | 5 | 3 | 3 | 2 |
| Z3 Treatment control / تحكم المعالجة | 20 | 2 | 3 | 3 | 3 |
| Z4 Pumping control / تحكم الضخ | 16 | 2 | 1 | 2 | 2 |
| Z5 Safety (SIS) / السلامة | 20 | 2 | 4 | 3 | 3 |
| Z6 Remote reservoirs / الخزانات البعيدة | 12 | 2 | 2 | 2 | 2 |
| Z7 Laboratory / المختبر | 4 | 0 | - | 1 | 0 |

Z4 was raised and Z5 lowered from the suggestion; the reasons are on sheet 8 and in the report. رُفع مستوى Z4 وخُفّض Z5 عن المقترح، والأسباب في الورقة 8 وفي التقرير.

## All risks / جميع المخاطر

| ID | Zone | Scenario | Today | After | Tolerable? |
|---|---|---|---:|---:|---|
| R01 | Z2 | Ransomware from a corporate PC reaches SCADA servers and HMIs<br>برنامج فدية من حاسب في الشركة يصل إلى خوادم SCADA والشاشات | 16 High | 6 Medium | Yes |
| R02 | Z1 | Attacker steals the shared vendor account and logs into SCADA from the internet<br>مهاجم يسرق حساب المورّد المشترك ويدخل إلى SCADA من الإنترنت | 16 High | 4 Low | Yes |
| R03 | Z3 | Chlorine dosing set-point changed from the engineering workstation<br>تغيير قيمة ضبط حقن الكلور من محطة الهندسة | 20 Critical | 5 Medium | Yes |
| R04 | Z3 | Forged Modbus write commands sent to the dosing PLC<br>إرسال أوامر كتابة Modbus مزوّرة إلى متحكم الحقن | 15 High | 5 Medium | Yes |
| R05 | Z2 | Old Windows 7 HMIs taken over through a known weakness<br>السيطرة على شاشات ويندوز 7 القديمة عبر ثغرة معروفة | 16 High | 8 Medium | **No** |
| R06 | Z2 | Contractor laptop or USB stick brings malware to an HMI<br>حاسب مقاول أو ذاكرة USB تنقل برنامجاً خبيثاً إلى شاشة تشغيل | 12 High | 6 Medium | Yes |
| R07 | Z2 | Attacker logs in with a default vendor password<br>مهاجم يدخل بكلمة مرور افتراضية من المورّد | 12 High | 4 Low | Yes |
| R08 | Z4 | Network storm stops pump control for hours<br>عاصفة شبكية توقف التحكم في المضخات لساعات | 12 High | 6 Medium | Yes |
| R09 | Z4 | Contractor loads the wrong PLC program during maintenance<br>مقاول يحمّل برنامج متحكم خاطئاً أثناء الصيانة | 9 Medium | 3 Low | Yes |
| R10 | Z5 | Safety system logic changed so a chlorine leak does not trip<br>تعديل منطق نظام السلامة فلا يفصل عند تسرب الكلور | 10 High | 5 Medium | Yes |
| R11 | Z5 | Tampered firmware installed on the safety controller<br>تثبيت برنامج ثابت معدّل على متحكم السلامة | 10 High | 5 Medium | Yes |
| R12 | Z6 | Attacker reaches a reservoir RTU over the public cellular network<br>مهاجم يصل إلى RTU خزان عبر شبكة الاتصال الخلوي العامة | 12 High | 6 Medium | Yes |
| R13 | Z6 | Intruder opens a reservoir cabinet and changes valve settings<br>متسلل يفتح خزانة خزان ويغيّر ضبط الصمامات | 9 Medium | 6 Medium | Yes |
| R14 | Z1 | Process data and drawings copied and leaked<br>نسخ بيانات العمليات والمخططات وتسريبها | 9 Medium | 6 Medium | Yes |
| R15 | Z2 | After an attack, systems cannot be rebuilt for days<br>بعد الهجوم يتعذر إعادة بناء الأنظمة لأيام | 12 High | 6 Medium | Yes |

## Arabic pictures / الصور بالعربي

![خريطة المخاطر](images/heatmaps-ar.png)

![المناطق والقنوات](images/zones-ar.png)

Built by `tools/make_example.py` from `data/example.yaml`.
