# Muhtasari kwa wakili – Zahanati Digital (SPEC 15.2)

> Hati hii **si ushauri wa kisheria**. Ni muhtasari wa kiufundi wa jinsi mfumo unavyofanya kazi na maswali yanayohitaji
> majibu ya wakili wa Tanzania (mwenye uzoefu wa sheria za afya, famasia na ulinzi wa taarifa binafsi) kabla ya uzinduzi.
> Maandishi yanayoonyeshwa kwa watumiaji yako `app/legal/texts/` (Kiswahili na Kiingereza) na yamewekwa alama RASIMU.

## 1. Huduma kwa ufupi
- Wateja wanaingia kwa OTP ya SMS, wanatafuta dawa kwenye famasia zilizoidhinishwa, wanaagiza na kulipa kwa simu (AzamPay:
  M-Pesa, Mixx by Yas/Tigo Pesa; Airtel baadaye). Famasia inaandaa oda na mteja anaichukua famasia.
- Dawa za agizo la daktari: mteja anapakia picha/PDF ya agizo, au anatumia agizo la kielektroniki lililoandikwa na daktari
  kwenye app. Famasia inahakiki kabla mteja hajalipa.
- Mazungumzo ya maandishi na madaktari waliothibitishwa (MCT, au baraza la Zanzibar), bila uhusiano wa awali, bila malipo
  kwa sasa. Daktari anaweza kuandika agizo la dawa ndani ya mazungumzo.
- HEDHI (kufuatilia hedhi), huduma ya kwanza na elimu ya afya ya uzazi iliyokaguliwa na madaktari.

## 2. Kinga zilizopo kwenye mfumo (kiufundi)
| Eneo | Kilichopo |
|---|---|
| Ridhaa | Mteja anakubali masharti/sera ya faragha na kutoa ridhaa ya wazi ya taarifa za afya kabla ya huduma za afya; toleo, tarehe, IP vinahifadhiwa; anaweza kuondoa ridhaa (`/api/v1/legal`). |
| Usimbaji | Taarifa za afya (HEDHI, ujumbe wa chat, maelezo ya daktari, rekodi za afya) na faili za maagizo/leseni zinasimbwa (Fernet/AES). HTTPS kila mahali. |
| Upatikanaji | Famasia inaona agizo la oda yake tu; chat inaonekana kwa mgonjwa na daktari tu (hata admin hawezi kuisoma). Kila upatikanaji wa taarifa nyeti unaandikwa kwenye audit log. |
| Muda wa kuhifadhi | Faili za maagizo miaka 2; HEDHI hadi mteja aifute au miaka 2 bila kutumia app. |
| Haki za mteja | Kuona/kupakua (HEDHI export), kufuta (HEDHI, rekodi), kuondoa ridhaa. |
| Uthibitisho | Famasia: leseni inapakiwa na admin anaidhinisha. Madaktari: namba ya usajili ya kipekee, admin anahakiki rejista na kuandika jina kama lilivyo. |

## 3. Maswali yanayohitaji majibu ya wakili
### A. Ulinzi wa taarifa binafsi – Personal Data Protection Act, 2022 (Cap. 44) na kanuni zake
1. Kampuni inapaswa kujisajili PDPC kama *data controller*, *data processor* au vyote? Famasia na madaktari kwenye jukwaa ni
   controllers huru, processors wetu, au controllers wa pamoja? Tunahitaji mikataba gani nao?
2. Afisa wa ulinzi wa taarifa binafsi (DPO): ni lazima kwa ukubwa wetu? Majukumu ya kuripoti kwa PDPC ni yapi?
3. Je, ridhaa ya wazi ya kubofya ndani ya app (pamoja na kumbukumbu ya toleo, tarehe na IP) inatosha kwa taarifa nyeti za
   afya? Watumiaji walio chini ya miaka 18 (hasa HEDHI na elimu ya uzazi): umri wa chini ni upi na ridhaa ya mzazi inahitajika?
4. Seva: tunapanga kuhifadhi data ndani ya Tanzania. Kama tutatumia wingu la nje (seva, backup, au watoa huduma kama SMS),
   kibali cha PDPC cha kuhamisha data nje kinahitajika? Kwa watoa huduma gani hasa?
5. Taarifa za uvunjaji wa usalama (breach): muda na utaratibu wa kuiarifu PDPC na watumiaji.
6. Muda wa kuhifadhi kumbukumbu za oda, malipo na audit log kwa sheria za kodi/biashara.

### B. Famasia na dawa – Pharmacy Act (Cap. 311) na kanuni za 2020
7. Pharmacy (Pharmacy Practice and the Conduct of Business of Pharmacy) Regulations, 2020 zina kanuni ya "online pharmacy
   services". Je, sisi (jukwaa) tunahitaji kibali cha Baraza la Famasia, au famasia zinazouza kupitia jukwaa ndizo zinahitaji?
   Masharti gani yanatuhusu (kwa mfano kuonyesha leseni, mfamasia anayesimamia)?
8. Pharmacy (Prescription Handling and Control) Regulations, 2020: picha/PDF ya agizo iliyopakiwa na mteja inakubalika kisheria
   kwa dawa za agizo, au famasia lazima ipokee agizo halisi wakati mteja anachukua dawa? Dawa gani (kwa mfano zinazodhibitiwa)
   zisiuzwe kabisa kupitia jukwaa?
9. Mfumo wa serikali wa e-Prescription: je, maagizo ya kielektroniki ya madaktari kwenye app yetu yanapaswa kuunganishwa nao au
   kufuata viwango vyake?
10. Uhakiki wa leseni za famasia (Baraza la Famasia) na madaktari (MCT, baraza la Zanzibar): utaratibu wetu wa kuhakiki kwa
    mikono unatosha? Tunawajibika vipi famasia/daktari akipoteza leseni?

### C. Ushauri wa daktari kwa mtandao (telemedicine)
11. Je, kuna miongozo ya Wizara ya Afya au MCT kuhusu ushauri wa daktari kwa maandishi kwa mtu asiye na uhusiano wa awali na
    daktari, na kuandika agizo la dawa bila kumwona mgonjwa? Masharti gani (kwa mfano dawa zisizoruhusiwa kuandikwa mtandaoni)?
12. Daktari ni mfanyakazi, mkandarasi, au mtumiaji huru wa jukwaa? Bima ya uzembe wa kitaaluma ni ya nani?
13. Madaktari wa Zanzibar wanaohudumia wagonjwa wa Tanzania Bara (na kinyume chake): leseni ipi inatumika?

### D. Malipo na biashara
14. Kupokea malipo kupitia aggregator (AzamPay) aliyeidhinishwa na Benki Kuu: tunahitaji leseni yoyote chini ya National Payment
    Systems Act, 2015, au inatosha mkataba na aggregator? Fedha zinaingia kwenye akaunti yetu au moja kwa moja kwa famasia?
15. Marejesho ya fedha: sera ya marejesho ni ya famasia (SPEC 4.4). Haki za mlaji (Fair Competition Act / sheria ya ulinzi wa
    mlaji) zinatuwajibisha nini kama jukwaa?
16. Kodi: VAT/EFD kwa mauzo ya dawa kupitia jukwaa ni jukumu la nani?

### E. Maudhui
17. Huduma ya kwanza na elimu ya uzazi zimekaguliwa na madaktari bingwa (jina, tarehe, toleo vinahifadhiwa). Tamko kwamba
    "maudhui ni ya jumla, si utambuzi" linatosha kupunguza dhima? Mkataba na madaktari wakaguzi unapaswa kusema nini?
18. Elimu ya uzazi wa mpango kwa vijana: kuna vikwazo vya umri au maudhui?

## 4. Nyaraka tunazotarajia kutoka kwa wakili
- Masharti ya matumizi na sera ya faragha zilizoidhinishwa (sw/en). Zibadilishe `app/legal/texts/`, kisha ongeza
  `LEGAL_VERSION` ili kila mteja akubali tena.
- Fomu ya ridhaa ya taarifa za afya (sw/en).
- Mikataba: famasia, madaktari, madaktari wakaguzi wa maudhui, AzamPay, Beem, mtoa huduma wa seva (data processing agreements).
- Orodha ya usajili/vibali: PDPC, Baraza la Famasia (kama inahitajika), BRELA/TIN, n.k.

## 5. Vyanzo vya kuanzia (kwa wakili kuhakiki)
- Personal Data Protection Act, 2022 (Cap. 44); kanuni za usajili na za ukusanyaji na uchakataji wa taarifa binafsi (2023); PDPC – pdpc.go.tz
- Pharmacy Act (Cap. 311); Pharmacy (Pharmacy Practice and the Conduct of Business of Pharmacy) Regulations, GN 267/2020; Pharmacy (Prescription Handling and Control) Regulations, 2020 – moh.go.tz
- Medical, Dental and Allied Health Professionals Act (MCT); sheria husika za Zanzibar
- National Payment Systems Act, 2015; Electronic Transactions Act, 2015; Cybercrimes Act, 2015
