"""『バーマティー』の科段・対訳・図解の目次を組み立てる。
使い方:  python3 bhamati_src/build.py <bhamati_devanagari.txt>
原文テキストは公開しないので、手元のファイルを渡す。体裁は vivarana_* の頁の <style>/<script> を借りる。"""
import re,sys,glob,os,html,json
here=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(here); sys.path.insert(0,here)
import src
src.DEV=sys.argv[1] if len(sys.argv)>1 else src.DEV
S=src.sections()
KN='〇一二三四五六七八九十'
def kan(n): return KN[n] if n<=10 else '十'+KN[n-10] if n<20 else str(n)
# ---- 原文の直し（GRETIL版・文脈による） ----
EM=[("परं परमहङ्कारास्पद","परस्परमहङ्कारास्पद"),("प्रतिपत्रोः","प्रतिपत्त्रोः"),("मासमग्मिहोत्रं","मासमग्निहोत्रं"),("शुक्लिमां न द्रव्य","शुक्लिमानं द्रव्य"),
("मतिनिर्वृत्तः","मतिनिर्वृतः"),("सामानाधिकण्य","सामानाधिकरण्य"),("हिगोसदृशो","हि गोसदृशो"),("ऽदीर्धश्चेति","ऽदीर्घश्चेति"),("बुद्ध्यादेः कार्यकारण","बुद्ध्यादेः कार्यकरण"),
("बाधोयत्नवत्त्वे","बाधोऽयत्नवत्त्वे"),("प्रसङ्गादि भावः","प्रसङ्गादिति भावः"),("देहेन्द्रियादिति व्यापारयन्","देहेन्द्रियादि व्यापारयन्"),("सोऽयमहंप्रत्ययीतम्","सोऽयमहंप्रत्ययी तम्"),("हिकुविन्दादयो","हि कुविन्दादयो"),("भेदाग्रह निबन्धनो","भेदाग्रहनिबन्धनो"),
# 第1規則
("दीर्धकाल","दीर्घकाल"),("अनिर्वचनीया नाद्यविद्या","अनिर्वचनीयानाद्यविद्या"),("निर्विचिकत्स","निर्विचिकित्स"),("निर्विचिकित्सावाक्यार्थ","निर्विचिकित्सवाक्यार्थ"),
("अविद्यासंस्कारानुवृत्तानुवर्तन्ते","अविद्यासंस्कारानुवृत्त्यानुवर्तन्ते"),("भगवान् विद्वद्विषयत्वं","भगवानविद्वद्विषयत्वं"),
("यजेत”दर्शपूर्णमासाभ्यामिष्ट्वा सोमेन यजेत।(","यजेत”("),("जिज्ञास्यब्रह्मणोऽशो","जिज्ञास्यब्रह्मणोंऽशो"),("विरागोऽनामानाभोगात्मिको","विरागो नामानाभोगात्मिको"),
("अविशेषाधायिनः ।","अविशेषाधायिनः"),("सर्वस्यपांसुल","सर्वस्य पांसुल"),("अत्मा स भोक्तुर","आत्मा स भोक्तुर"),("ब्रह्म जिज्ञासेति सिद्धम्","ब्रह्मजिज्ञासेति सिद्धम्"),("कर्त्ता इत्यन्तेन","कर्ता इत्यन्तेन"),
# 第2規則
("यत्र यद्यपि ब्रह्मस्वरूपज्ञानस्य","अत्र यद्यपि ब्रह्मस्वरूपज्ञानस्य"),("स्वाभाविकत्वे वा सर्वज्ञासर्वशक्ति","स्वाभाविकत्वे वासर्वज्ञासर्वशक्ति"),("वैशेषिककादय","वैशेषिकादय"),("ब्रह्मावगतेर्निवृत्तिर","ब्रह्मावगतेर्निर्वृत्तिर"),
("ब्रह्मघ्नश्च तद्वारणविधि","ब्रह्मघ्नश्च तद्धारणविधि"),("निषेधतद्वारणायोश्च","निषेधतद्धारणयोश्च"),("यथास्थाणुर्वा पुरुषो वेतिस्थाणौ","यथा स्थाणुर्वा पुरुषो वेति स्थाणौ"),("पुर्वसूत्रसङ्गति","पूर्वसूत्रसङ्गति"),
# 第3規則
("सर्वविषयतातदन्वितं","सर्वविषयता, तदन्वितं"),("भेदभिन्नस्यवेदस्येत्यादिः","भेदभिन्नस्य वेदस्येत्यादिः"),("यत्राशक्तस्तदय","यत्राशक्तास्तदय"),("मविच्छिन्नामिच्छन्ते वेद","मविच्छिन्नामिच्छन्तो वेद"),
# 第4規則
("'यतो वा इमानि भूतानि”","“यतो वा इमानि भूतानि”"),("किञ्चिदहीनं जीहासति","किञ्चिदहीनं जिहासति"),("तत्त्वसक्षात्कारः","तत्त्वसाक्षात्कारः"),("पुरुषार्थस्यदुःख","पुरुषार्थस्य दुःख"),("त्येतावन्मात्रस्यस्ववाक्य","त्येतावन्मात्रस्य स्ववाक्य"),
("ज्ञानेन विषेयेण","ज्ञानेन विषयेण"),("इत्यत्र विदर्शनमुक्तम्","इत्यत्र निदर्शनमुक्तम्"),("'यूपे पशुं बध्नाति”","“यूपे पशुं बध्नाति”"),("'ब्रह्म वेद ब्रह्मैव भवति”","“ब्रह्म वेद ब्रह्मैव भवति”"),
("संप्रत्ययोयत्","संप्रत्ययो यत्"),("'यैस्तु द्रव्यं","“यैस्तु द्रव्यं"),("तदस्या विषयीभूतोदासीन","तदस्याविषयीभूतोदासीन"),("तस्य नित्यवात्","तस्य नित्यत्वात्"),
("उपनिषदान्तत्परत्वं","उपनिषदां तत्परत्वं"),("रुन्नयनहोतोः","रुन्नयनहेतोः"),("पुत्रस्ते जातैति","पुत्रस्ते जात इति"),("तदवच्छेदकः कार्यकारण","तदवच्छेदकः कार्यकरण"),("साक्षितच्च","साक्षि तच्च"),
("यथाकस्यैष","यथा कस्यैष"),("उत्तरंराज्ञ","उत्तरं राज्ञ"),("उत्तरम्फलिन","उत्तरम् फलिन"),("त्रैकाल्यानविच्छन्न","त्रैकाल्यानवच्छिन्न"),("कार्यकारणाभाव","कार्यकारणभाव"),("रूपावगममपर्यवसानाद","रूपावगमपर्यवसानाद"),
("उपलब्घ्यनुपलब्ध्यव्यवस्थातोविशेष","उपलब्ध्यनुपलब्ध्यव्यवस्थातो विशेष"),("साक्षात्कारोऽवगतस्त","साक्षात्कारोऽवगतिस्त"),("समुच्छेदःसद","समुच्छेदः सद"),("यतःस्वप्र","यतः स्वप्र"),("जीवात्मातत्साक्षि","जीवात्मा तत्साक्षि"),("चात्मानः प्रकाशस्य","चात्मनः प्रकाशस्य"),
# 第5〜第11規則
("क्षुतं “तदैक्षत","श्रुतं “तदैक्षत"),("चिदात्मनःसर्Sवज्ञता","चिदात्मनः सर्वज्ञता"),("जीवोनिद्राण","जीवो निद्राण"),("मन अख्यं","मन आख्यं"),("द्वतीयस्य चद्रमसः","द्वितीयस्य चन्द्रमसः"),("प्रतिषेधाचेतनोपादान","प्रतिषेधाच्चेतनोपादान"),("स्यादेतेत्","स्यादेतत्"),("वचनस्थथा","वचनस्तथा"),("चाचेतनं कारणमात्मन","च चेतनं कारणमात्मन"),("'तदैक्षत”","“तदैक्षत”"),
# 第12〜第21規則
("'गौणप्रवाह","“गौणप्रवाह"),("आनन्दप्राचुर्य हि","आनन्दप्राचुर्यं हि"),("बीजमनुभाष्यं दूष","बीजमनुभाष्य दूष"),("ब्राह्मण्येव स्वार्थे","ब्रह्मण्येव स्वार्थे"),("संसार्येव कार्यकारणसङ्घात","संसार्येव कार्यकरणसङ्घात"),("कार्यकारणात्मके जीवे","कार्यकरणात्मके जीवे"),("निराङ्कुश","निरङ्कुश"),
# 第22〜第31規則
("क्कचिदाकाश","क्वचिदाकाश"),("परात्माने","परात्मनि"),("विपरर्यासा","विपर्यासा"),("गङ्गपदम","गङ्गापदम"),("वासर्वभूत","वा सर्वभूत"),("संशयःकिमयं","संशयः किमयं"),("कार्यकारणसङ्घातरूप","कार्यकरणसङ्घातरूप"),("दिन्द्रिविषय","दिन्द्रियविषय"),("बाह्यात्तोजसो","बाह्यात्तेजसो"),("त्रिवत्कृत","त्रिवृत्कृत"),("'एकैकां","“एकैकां"),("र्बह्मेति","र्ब्रह्मेति"),("भिहितिमिति","भिहितमिति"),("'अनेकलिङ्ग","“अनेकलिङ्ग"),("प्ररब्ध","प्रारब्ध"),("तथाहिगायत्री","तथाहि गायत्री"),
# 第1章第2節
("कार्यकारणसङ्घातात्मनो","कार्यकरणसङ्घातात्मनो"),("कार्यकारणसङ्घातो","कार्यकरणसङ्घातो"),("कार्यकारणसङ्घातः स्थितः","कार्यकरणसङ्घातः स्थितः"),("कार्यकारणसमुदाय","कार्यकरणसमुदाय"),
("तर्ह्येदनः","तर्ह्योदनः"),("अनश्रन्न","अनश्नन्न"),("रशाब्दत् , वातनर्थत्वाच्च","रशाब्दत्वात् , अनर्थत्वाच्च"),("मुद्धाटयति","मुद्घाटयति"),("चिन्तोद्धाटिता","चिन्तोद्घाटिता"),
("'नियताधार","“नियताधार"),("'अनिष्पन्ना","“अनिष्पन्ना"),("'एतदमृत","“एतदमृत"),("'य एषो","“य एषो"),("'स्वकर्मो","“स्वकर्मो"),("मिषा भिया","भीषा भिया"),("भामानी भान","भामानि भान"),
("इत्येदप्य","इत्येतदप्य"),("साधाण्यानु","साधारण्यानु"),("दृष्टृत्वादि","द्रष्टृत्वादि"),("चक्षुःक्षोत्र","चक्षुःश्रोत्र"),("चिदात्मानिर्वाच्यः","चिदात्मा निर्वाच्यः"),("द्वाराद्वारि","द्वारद्वारि"),("ब्रह्मणोपरि","ब्रह्मणोऽपरि"),("हेतुमिति विभ्रमे","हेतुमति विभ्रमे"),("कस्मिन्नु भवत इति","कस्मिन्नु भगव इति"),("प्राचीन शाल","प्राचीनशाल"),("ब्रहिःसारू","बर्हिःसारू"),
("चात्मात्मशब्दस्यस्वभाव","चात्मा, आत्मशब्दस्य स्वभाव"),("पवनुपर्गापत्तेः","पवर्गानुपपत्तेः"),("साक्षाच्छुत्युक्तं","साक्षाच्छ्रुत्युक्तं"),("'भेदव्यपदेशात्”","“भेदव्यपदेशात्”"),("किन्तु“जानथ","किन्तु “जानथ"),
("संशयःकिं प्राणो","संशयः - किं प्राणो"),("मपृष्ठेन भूमो","मपृष्टेन भूमो"),("वादित्वाद्वयवच्छि","वादित्वाद्व्यवच्छि"),("कथं चित्प्राणविषय","कथञ्चित्प्राणविषय"),
("रूपधेयस्यनामधेया","रूपधेयस्य नामधेया"),("रम्बरान्तरधृते","रम्बरान्तधृते"),("'नान्यत्”","“नान्यत्”"),("श्वरागद्यदन्य","श्वराद्यदन्य"),
("'कार्यब्रह्मजन","“कार्यब्रह्मजन"),("'अथ यदिदमस्मिन्","“अथ यदिदमस्मिन्"),("'उपलब्धेरधिष्ठानं","“उपलब्धेरधिष्ठानं"),("'अस्मिन्कामाः”","“अस्मिन्कामाः”"),("'तथाहि दृष्टम्”","“तथाहि दृष्टम्”"),("'लिङ्गं च”","“लिङ्गं च”"),("'सम्प्रसादोऽस्माच्छ","“सम्प्रसादोऽस्माच्छ"),
("समुत्थनाभ्यां","समुत्थानाभ्यां"),("तत्प्रक्षयाया चरा","तत्प्रक्षयाय चरा"),("ऽक्षण दर्शितः","ऽक्षिणि दर्शितः"),("विरहतीति","विहरतीति"),("परमात्मानमृताभयादि","परमात्मानममृताभयादि"),("प्रजापतिर्ग्राह्यति","प्रजापतिर्ग्राहयति"),
("'अभानं तेजसो","“अभानं तेजसो"),("वन्ह्ययः पिण्ड","वह्न्ययःपिण्ड"),("भान्तत्”","भान्तम्”"),("तत्ज्योतिषां","तज्ज्योतिषां"),("'नाञ्जसा मान","“नाञ्जसा मान"),("परमात्मानः, स्थान","परमात्मनः, स्थान"),("परमात्मान इह","परमात्मन इह"),("'एतद्वै तत्”","“एतद्वै तत्”"),
("देवदीनां प्राचि","देवादीनां प्राचि"),("व्यवहिताविप्रकृष्टादि","व्यवहितविप्रकृष्टादि"),("तदेव स्यादित्याचक्षते","तदेव त्यदित्याचक्षते"),("बुद्धिवालिख्य","बुद्धावालिख्य"),("तथागव्यक्तिराजानत","तथा गव्यक्तिराजानत"),("मुख्यमिवैकं","मुखमिवैकं"),("बधिकेति","बाधिकेति"),
("तदवच्छिन्नाश्छ","तदवच्छिन्नाश्च"),("प्रलयाभ्ययुपगमे","प्रलयाभ्युपगमे"),("यद्यपिप्राणमात्रा","यद्यपि प्राणमात्रा"),("लक्षणा विद्यावशेष","लक्षणाविद्यावशेष"),("वेदव्यहारानु","वेदव्यवहारानु"),("प्रकर्षोेऽपि","प्रकर्षोऽपि"),("सामर्थ्याविपर्ययो","सामर्थ्यविपर्ययो"),("'अग्निर्वा अकामयत”","“अग्निर्वा अकामयत”"),
("ब्रह्मविद्या स्वविशेषेण","ब्रह्मविद्यास्वविशेषेण"),("संवलितैरूत्पन्न","संवलितैरुत्पन्न"),("उदीचिभिरति","उदीचीभिरति"),("पञ्चकप्रपञ्चमापक्षते","पञ्चकप्रपञ्चमाचक्षते"),("खलुप्रत्यक्षादि","खलु प्रत्यक्षादि"),("विपल्वते","विप्लवते"),("गमयुतिमल","गमयितुमल"),("तेष तेषु","तेषु तेषु"),
("व्यावर्तयतिइत्यन्तम्","व्यावर्तयति इत्यन्तम्"),("प्रवृत्तौ नान्तरीयम्","प्रवृत्तौ नान्तरीयकम्"),("अपौरुषेयता स्वतः","अपौरुषेयतया स्वतः"),("तद्यान्यपरेभ्यो","तथान्यपरेभ्यो"),("पदार्थस्मृतयः पर्यवसन्ति","पदार्थस्मृतयः पर्यवस्यन्ति"),("सकृच्चछ्रुतस्य","सकृच्छ्रुतस्य"),("प्रत्यक्षादमूलेभ्यो","प्रत्यक्षादिमूलेभ्यो"),
("क्रतुसबन्धः","क्रतुसम्बन्धः"),("चाध्यनसंस्कृतेन","चाध्ययनसंस्कृतेन"),("प्रतिषेधात्समृतेश्च","प्रतिषेधात्स्मृतेश्च"),("इति स युग्वा","इति सयुग्वा"),("यतु वायुविज्ञानात्","यत्तु वायुविज्ञानात्"),("'अपपुनर्मृत्युं","“अप पुनर्मृत्युं"),("सान्नं ज्योतिष्टोम","साह्नं ज्योतिष्टोम"),("तिस्र उसपदः","तिस्र उपसदः"),("अत्रैव समनीयन्ते","अत्रैव समवनीयन्ते"),("निरूपाधिनित्य","निरुपाधिनित्य"),("निर्वाढृ","निर्वोढृ"),("'आदिमध्यावसानेषु","“आदिमध्यावसानेषु")]
used=set()
def clean(t):
    for a,b in EM:
        if a in t: t=t.replace(a,b); used.add(a)
    t=t.replace("''","’"); t=re.sub(r"(^|[\s(])’\s*(?=\S)",r"\1‘",t); t=re.sub(r"(^|\s)'(?=\S)",r"\1‘",t)
    t=t.replace("’ अ","‘अ") if "’ अ" in t and "‘" not in t else t
    return re.sub(r'\s*,\s*',', ',t).strip()
PRAT=set([24,34,37,42,48,49,104,112,116,119,124,131,143,146,157,164,211,221,256,298,303,307,309,349,359,365,367,386,391,398,399,400,402,410,412,415,422,424,426,434,442,445,449,458,465,467,470,474,476,478,481,492,496,504,506,508,510,514,522,536,541,548,551,557,560,562,565,568,571,574,577,578,582,584,597])
PRAT3=set([1,12,14,23,28,30,47,55,67,73,79,84,90,130,132,243,258,267,273,282,284,287,288,291,297,300,311,316,318,324,327,342,347,356,358,360,362,364,366,383,385,396,399,410,416,417,419,427,429,432,436,439,443,452,458,460,468,473,485,498,510,513,516,522,526,529,531,534,535,538,544,551,553,566,576,581,583,587,590,594])
PRAT4=set([1,3,4,17,19,20,21,25,27,39,53,56,59,61,72,74,75,79,81,88,90,92,94,99,105,106,112,115,118,120,122,124,126,129,132,138,145,148,151,160,162,164,172,173,175,179,188,190,193])
PRATS={'':PRAT,'1-3':PRAT3,'1-4':PRAT4,'1-5':{0,3,7,12,15,19,22,24,26,33,35,38,70},
'1-6':{1,15,20,26,28,31,35,37,39,42,45,47,58,60,81,97,105,107,115,126,133,135,169,171,175,177,184,186,196,199,202,223,225,230,284,287,289,291,293,298,302,304,307,309,311,354,356,365,367,370,372,385,387,389,391,399,405,407,417,419,423,427,429,437,440,442,443,450,453,456,458,464,467,471,473,475,477,480,481,483,504,510,514,517,524,525,529,531,533,554,558,560,565,570,577,586,590,593,595,600,601,603,614,624,627,634,641,647,663,667,670,671,682,684,688,690,692,732,734,737,742,744,745,753,755,757,777,784,787,791,793,795,797,804,806,808,810,815,819,822,825,827,830,832,834,837,839,844,848,851,857,860,862,865,868,872,877,879,881,886,888,893,896,904,909,910,912,918,922,923,925},
'1-7':{60,64,73,77,79,80,83,150,160,171,174,177,179,181,185,187,190,194,196,197,200,205,206,209,211,215,217,219,228,229,231,236,242,251,252,254,256,259},
'1-8':{1,5,8,11,12,20,24,27,28,29,30,31,33,53,63,75,81,83,90,93,94,102,107,109,113,141,150,157,159,161,162,163,165,166},'1-9':{0,46,49,51},'1-10':{0,18,20,47,48,52},'1-11':{0,39},'1-12':{0,6,8,40,43,45,48,51,53,54,57,60,61,80,83,85,86,90,130,132,142,167,169,171,184,192},'1-13':{0,56,58,63,65,69},'1-14':{1,4,6,10,70,78,83,89,94,95},'1-15':{0},'1-16':{0,2,4,6,8,12,16,22,46,53,60,63,66,67,70,73,77,80,82,84},
'1-17':{0,24,40,48,50,62,65,69,74,95,103,109,112,116,133,135,138,139},'1-18':{0,57},'1-19':{0,41,68,70,74,88,90,92,95,98,99,101,110},'1-20':{0,39,50,52,58,60,74,79,86,89,93,97,99,101,104,106,110},
'1-21':{0,11,15,43,50,54,55,58,67,81,83,86,89,95,98,100,107,114},'1-22':{0,46,47,72,75,76,80,82},'1-23':{0,48,51,56,60},'1-24':{0,29},
'1-25':{0,8,12,14,16,18,36,39,41,46,60,62,76,78,81,84,99,100,104,111,113,115,118,122,130,133,138,140,146,151,168,172,178,237,245,246,249,255,262,264,270,274,277,283,286,289,295,301,307,310,325,327,330},
'1-26':{0,25,27,31,35,37,43,49,55,57,59,67,68,70},'1-27':{0,20,38,39,42,44,46,48,50,55},
'1-28':{0,2,5,8,11,16,20,26,28,30,47,49,58,80,82,85,88,91,97,98,104,107,114,116,145,170,196,209,214,221,226,228,230,231,262,263,265,269,271,283,291,292,295,299,300,302,303,316,328,331,335,339,360,365,367,372,377,395,396,401,403,418,419,421,423,427,429,431,441,509,522,524,525},
'1-29':{0,2,4,46,51,53,55,64,67,69,102,109,110,112,123,131,133,139,142,152,154},'1-30':{0,12,17,18,20,24},'1-31':{0},'1-32':{0,8},'1-33':{0,31,34,35}}
SPLIT={'1-3':{212:'तत्किमिदानीम'},'1-2':{198:' हन्त ',258:'अन्ये तु',295:'तदिदमुक्तम्',540:'अविद्यावत्पुरुष'}}
def units(k):
    """(番号, 文, 段落の頭か)。番号 n.5 は文の途中で分けた後半"""
    out=[]
    for i,(x,f) in enumerate(src.sents(S[k][1])):
        if i in SPLIT.get(k,{}):
            j=x.index(SPLIT[k][i]); out+=[(i,x[:j],f),(i+.5,x[j:],False)]
        else: out.append((i,x,f))
    return out
U={'M':units('1-1'),'':units('1-2')}
# 表示用の文番号。出典の「४ । ४ । २२」で切れた続きは、前の文に数えこむ
NUM={}
def setnum(k):
    U[k]=units(k); n=0; op=False; d={}
    for i,(x,f) in enumerate(src.sents(S[k][1])):
        if not op and not (k,i) in CONT: n+=1
        d[i]=n; op=(x.count('(')>x.count(')')) if not op else x.count(')')<=x.count('(')
    NUM[k]=d
CONT={('1-3',488)}
def load(p):
    d={'sec':[],'src':''}; cur=None
    for l in open(p,encoding='utf-8'):
        l=l.rstrip('\n')
        if l.startswith('#'): k,v=l[1:].split(' ',1); d[k]=v
        elif l.startswith('== '): t,p_,sk=[x.strip() for x in l[3:].split('|')]; d['sec'].append(dict(t=t,p=p_,sk=sk,b=[]))
        elif l.startswith('@@ '):
            s,p_,t=[x.strip() for x in l[3:].split('|')]
            cur=dict(k='M' if s[0]=='M' else d['src'],s=float(s.lstrip('M')),p=p_,t=t,tr=[''],ex=[],nt=[]); d['sec'][-1]['b'].append(cur); mode='tr'
        elif cur is None: continue
        elif l.startswith('>> '): cur['ex'].append(l[3:])
        elif l.startswith('!! '): cur['nt'].append(l[3:])
        elif not l.strip(): cur['tr'].append('')
        else: cur['tr'][-1]+=l
    return d
PARTS=[load(p) for p in sorted(glob.glob(here+'/part*.txt'))]
allb=[b for d in PARTS for s in d['sec'] for b in s['b']]
# 各ブロックの原文範囲＝次のブロックの頭まで。全文が一度ずつ現れることを確かめる
SRCS=list(dict.fromkeys(d['src'] for d in PARTS))
for k in SRCS:
    if k: setnum(k)
seen={k:[] for k in U}
END={d['src']:int(d['end']) for d in PARTS if 'end' in d}  # 途中まで公開している節の、最後の文
for i,b in enumerate(allb):
    nx=next((c['s'] for c in allb[i+1:] if c['k']==b['k']),END.get(b['k'],1e9-1)+1)
    b['u']=[u for u in U[b['k']] if b['s']<=u[0]<nx]; assert b['u'],b['t']; seen[b['k']]+=[u[0] for u in b['u']]
assert seen['']==[u[0] for u in U['']], '原文にもれ'
for k in SRCS: assert seen[k]==[u[0] for u in U[k] if u[0]<=END.get(k,1e9)], (k,'原文にもれ')
assert seen['M']==[u[0] for u in U['M'] if u[0]>=1]
def deva(b):
    o=[]
    for n,x,f in b['u']:
        x=html.escape(clean(x),quote=False)
        if n in PRATS.get(b['k'],()): x='<b>'+x+'</b>'
        o.append(('<br>' if b['k']=='M' and o else ' ' if o else '')+x)
    return re.sub(r'(?<=[०-९])\s*।\s*(?=[०-९])','.',''.join(o)) if b['k'] in G and b['k'] else ''.join(o)
def rng(b):
    a,z=int(b['u'][0][0]),int(b['u'][-1][0])
    if b['k']=='M': v=(a+1)//2; return f'第{v}偈'
    if b['k']: a,z=NUM[b['k']][a]-1,NUM[b['k']][z]-1
    return f'文{a+1}' if a==z else f'文{a+1}–{z+1}'
def srng(bs):
    r=[rng(b) for b in bs]
    if len(r)==1:return r[0]
    return r[0].split('–')[0]+'–'+re.sub(r'^(文|第)','',r[-1].split('–')[-1])
PILL={'p':('g','反論'),'s':('c','定説')}
pill=lambda p:f'<span class="pill {PILL[p][0]}">{PILL[p][1]}</span>' if p in PILL else ''
tg=lambda p:f'<span class="tg {p}">{PILL[p][1]}</span>' if p in PILL else ''
SITE='https://advaitasharada.sringeri.net/read/bhamati/'
N=len(PARTS)
rd=lambda f:open(os.path.join(ROOT,f),encoding='utf-8').read()
def wr(f,s):
    p=os.path.join(ROOT,f); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(s)
def head(base,title,desc):
    h=base[:base.index('</style>')+8]
    h=re.sub(r'<title>.*?</title>',f'<title>{title}</title>',h); return re.sub(r'(<meta name="description" content=").*?"',lambda m:m[1]+desc+'"',h)
zu=lambda n:f'zu{n:02d}.html'
hasz=[os.path.exists(f'{here}/{zu(i+1)}') for i in range(len(PARTS)+9)]
# ======== 対訳 ========
TB=rd('vivarana_taiyaku/part06.html').replace('</style>','.mula{scroll-margin-top:84px}</style>',1)
for i,d in enumerate(PARTS,1):
    nb=0
    for j,s in enumerate(d['sec'],1):
        for b in s['b']: nb+=1; b['id']=f'b{nb}'; b['part']=i
    d['n']=nb
# 論題ごとのまとまり：名まえ・科段の番号・id
G={'':dict(t='序論・附託の論',no='0',id='k0',sec='1-2',url='1-2'),'1-3':dict(t='第1規則',no='1.1.1',id='k1-1-1',sec='1-3',url='1-3',h='第1規則（1.1.1）：ブラフマンを知ろうとすること'),
'1-4':dict(t='第2規則',no='1.1.2',id='k1-1-2',sec='1-4',url='1-4',h='第2規則（1.1.2）：世界の生まれるもと'),
'1-6':dict(t='第4規則',no='1.1.4',id='k1-1-4',sec='1-6',url='1-6',h='第4規則（1.1.4）：聖典の言葉の一致'),
'1-7':dict(t='第5〜第11規則',no='1.1.5',id='k1-1-5',sec='1-7',url='1-7',h='第5〜第11規則（1.1.5）：「見た」とあるから'),
'1-8':dict(t='第12〜第19規則',no='1.1.6',id='k1-1-6',sec='1-8',url='1-8',h='第12〜第19規則（1.1.12）：喜びから成るもの'),
'1-9':dict(t='第20・第21規則',no='1.1.7',id='k1-1-7',sec='1-9',url='1-9',h='第20・第21規則（1.1.20）：太陽の中、眼の中の人'),
'1-10':dict(t='第22規則',no='1.1.8',id='k1-1-8',sec='1-10',url='1-10',h='第22規則（1.1.22）：「虚空」という名'),
'1-11':dict(t='第23規則',no='1.1.9',id='k1-1-9',sec='1-11',url='1-11',h='第23規則（1.1.23）：「息」という名'),
'1-12':dict(t='第24〜第27規則',no='1.1.10',id='k1-1-10',sec='1-12',url='1-12',h='第24〜第27規則（1.1.24）：天のかなたの光'),
'1-13':dict(t='第28〜第31規則',no='1.1.11',id='k1-1-11',sec='1-13',url='1-13',h='第28〜第31規則（1.1.28）：「私は息である」'),
'1-14':dict(t='第1章第2節 第1〜第8規則',no='1.2.1',id='k1-2-1',sec='1-14',url='1-14',h='第1〜第8規則（1.2.1）：心から成るもの'),
'1-15':dict(t='第1章第2節 第9・第10規則',no='1.2.2',id='k1-2-2',sec='1-15',url='1-15',h='第9・第10規則（1.2.9）：すべてを食べるもの'),
'1-16':dict(t='第1章第2節 第11・第12規則',no='1.2.3',id='k1-2-3',sec='1-16',url='1-16',h='第11・第12規則（1.2.11）：洞窟に入った二人'),
'1-17':dict(t='第1章第2節 第13〜第17規則',no='1.2.4',id='k1-2-4',sec='1-17',url='1-17',h='第13〜第17規則（1.2.13）：眼の中に見える人'),
'1-18':dict(t='第1章第2節 第18〜第20規則',no='1.2.5',id='k1-2-5',sec='1-18',url='1-18',h='第18〜第20規則（1.2.18）：内から治めるもの'),
'1-19':dict(t='第1章第2節 第21〜第23規則',no='1.2.6',id='k1-2-6',sec='1-19',url='1-19',h='第21〜第23規則（1.2.21）：見えないもの'),
'1-20':dict(t='第1章第2節 第24〜第32規則',no='1.2.7',id='k1-2-7',sec='1-20',url='1-20',h='第24〜第32規則（1.2.24）：すべての人に宿る火'),
'1-21':dict(t='第1章第3節 第1〜第7規則',no='1.3.1',id='k1-3-1',sec='1-21',url='1-21',h='第1〜第7規則（1.3.1）：天と地の住まい'),
'1-22':dict(t='第1章第3節 第8・第9規則',no='1.3.2',id='k1-3-2',sec='1-22',url='1-22',h='第8・第9規則（1.3.8）：限りなく大きいもの'),
'1-23':dict(t='第1章第3節 第10〜第12規則',no='1.3.3',id='k1-3-3',sec='1-23',url='1-23',h='第10〜第12規則（1.3.10）：滅びないもの'),
'1-24':dict(t='第1章第3節 第13規則',no='1.3.4',id='k1-3-4',sec='1-24',url='1-24',h='第13規則（1.3.13）：見られる、かの人'),
'1-25':dict(t='第1章第3節 第14〜第21規則',no='1.3.5',id='k1-3-5',sec='1-25',url='1-25',h='第14〜第21規則（1.3.14）：心臓の中の小さな空'),
'1-26':dict(t='第1章第3節 第22・第23規則',no='1.3.6',id='k1-3-6',sec='1-26',url='1-26',h='第22・第23規則（1.3.22）：その光にしたがって輝く'),
'1-27':dict(t='第1章第3節 第24・第25規則',no='1.3.7',id='k1-3-7',sec='1-27',url='1-27',h='第24・第25規則（1.3.24）：親指ほどの人'),
'1-28':dict(t='第1章第3節 第26〜第33規則',no='1.3.8',id='k1-3-8',sec='1-28',url='1-28',h='第26〜第33規則（1.3.26）：神々の資格'),
'1-29':dict(t='第1章第3節 第34〜第38規則',no='1.3.9',id='k1-3-9',sec='1-29',url='1-29',h='第34〜第38規則（1.3.34）：シュードラの資格'),
'1-30':dict(t='第1章第3節 第39規則',no='1.3.10',id='k1-3-10',sec='1-30',url='1-30',h='第39規則（1.3.39）：世界をふるえさせるもの'),
'1-31':dict(t='第1章第3節 第40規則',no='1.3.11',id='k1-3-11',sec='1-31',url='1-31',h='第40規則（1.3.40）：最高の光'),
'1-32':dict(t='第1章第3節 第41規則',no='1.3.12',id='k1-3-12',sec='1-32',url='1-32',h='第41規則（1.3.41）：名と形をになう空'),
'1-33':dict(t='第1章第3節 第42・第43規則',no='1.3.13',id='k1-3-13',sec='1-33',url='1-33',h='第42・第43規則（1.3.42）：眠りと死のときの自己'),
'1-5':dict(t='第3規則',no='1.1.3',id='k1-1-3',sec='1-5',url='1-5',h='第3規則（1.1.3）：聖典のもと、聖典によって')}
cnt={}
for d in PARTS:
    g=G[d['src']]; cnt[d['src']]=q=cnt.get(d['src'],0)+1; d['loc']=q; d['kid']=f"{g['id']}-{q}"; d['no']=f"{g['no']}.{q}"; d['g']=g
def grp(k): return [(i,d) for i,d in enumerate(PARTS,1) if d['src']==k]
NEXT='第1章第4節から（「推理されたもの」、サーンキヤ学派との対決）'
RN='第1章第1節〜第3節の全部'; PT='（途中まで）' if END else ''
for i,d in enumerate(PARTS,1):
    t=d['title']; kid=d['kid']; no=d['no']; g=d['g']
    allr=srng([b for s in d['sec'] for b in s['b'] if b['k']==d['src']])
    o=[head(TB,f'Bhāmatī 対訳（{kan(i)}）{t}',f'ヴァーチャスパティ・ミシュラ『バーマティー』の対訳 第{i}冊。{t}（{g['t']} {allr}）。')]
    zl=f'<div><b>図解</b>この冊の要点を図と表にまとめたものは<a href="../bhamati_kaidai/{zu(int(d["zu"]))}">図解{d["zu"]}</a>にある</div>' if hasz[int(d['zu'])-1] else ''
    short=lambda x,n=14:x if len(x)<=n else x[:n]+'…'
    o.append(f'''
</head>
<body>
<p class="bt-nav" style="font-family:'Zen Kaku Gothic New',sans-serif;font-size:.9rem;margin:1rem max(1rem,calc(50% - 23rem));padding:0"><a href="index.html">対訳の目次</a>　｜　<a href="../bhamati_kadan.html#{kid}">目次と詳しい科段</a>　｜　<a href="../bhamati_kaidai/index.html">図解</a>　｜　<a href="../index.html#vacaspati">資料一覧</a></p>
<nav class="toc" aria-label="目次">
  <ol>
    <li><a href="#intro">入口</a></li><li><a href="#map">全体の地図</a></li><li><a href="#kada">科段</a></li>{''.join(f'<li><a href="#s{j}"><b>{j}</b>{short(s["t"])}</a></li>' for j,s in enumerate(d['sec'],1))}
  </ol>
</nav>

<header class="hero wrap">
  <div class="eyebrow">不二一元論ヴェーダーンタを読む</div>
  <h1>Bhāmatī 対訳（{kan(i)}）</h1>
  <p class="deva-title" lang="sa">भामती — {d['deva']}</p>
  <p class="sub">ヴァーチャスパティ・ミシュラ『バーマティー』を，原文・和訳でテキスト順に読む</p>
  <span class="sample">分冊{i}　{t}（{g['t']} {allr}）</span>
  <p>{d['lede']}</p>
</header>

<main>
<section id="intro" class="first wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">まず30秒で</h2></div>
  <dl class="facts">
    <div><dt>本文</dt><dd>Vācaspatimiśra（ヴァーチャスパティ・ミシュラ）『バーマティー』<br><small>9〜10世紀ごろの学者。この書から、不二一元論の「バーマティー学派」の名が出た</small></dd></div>
    <div><dt>何の注釈か</dt><dd>シャンカラ『ブラフマ・スートラ注解』への注釈<br><small>訳文の太字「　」は、おもに『注解』の言葉の引用</small></dd></div>
    <div><dt>底本</dt><dd>Advaita Sharada（シュリンゲーリ）のデータ<br><small><a href="{SITE}{g['url']}">{'1-1・1-2' if i==1 else g['url']}</a>。GRETIL のデータとつき合わせ、くずれた所を直した。刊本とは照合していない</small></dd></div>
    <div><dt>番号</dt><dd>「文」の番号<br><small>刊本の頁ではない。底本のデータの{g['t'].split('・')[0]}の部分を、句点で区切って数えたもの</small></dd></div>
    <div><dt>和訳</dt><dd>このページのためにサンスクリットから訳したもの<br><small>［　］は訳者の補い，（　）は言い換え・原語</small></dd></div>
    <div><dt>この対訳</dt><dd>{d['n']}のブロック<br><small>論の切れ目で分けた。省いた所のない全文の訳</small></dd></div>
  </dl>

  <h3>このページの読み方</h3>
  <div class="howto">
    <div><b>番号</b>「科段」は<a href="../bhamati_kadan.html#{kid}">詳しい科段</a>の同じ箇所へのリンク，<span class="pg">文55–60</span> は底本の中の位置</div>
    <div><b>原文</b>デーヴァナーガリー。太字は、おもに『注解』からの引用句</div>
    <div><b>色の札</b><span class="pill g">反論</span> は論敵の主張や予想される反論，<span class="pill c">定説</span> は著者の答え</div>
    <div><b>解説</b>灰色の欄。論の流れ，術語，論敵を短く説明した</div>
    {zl}
  </div>
</section>

<section id="map" class="wrap">
  <div class="sec-head"><h2 style="grid-column:1/-1">全体の地図</h2><span class="sub">論の順にしたがって分けた。右の列はその節の小見出し</span></div>
  <div class="tbl">
    <table>
      <thead><tr><th>節</th><th>見出し</th><th>範囲</th><th>小見出し</th></tr></thead>
      <tbody>{''.join(f'<tr><td class="num">{j}</td><td class="k"><a href="#s{j}">{s["t"]}</a></td><td class="num">{srng(s["b"])}</td><td class="sm">{"／".join(b["t"] for b in s["b"])}</td></tr>' for j,s in enumerate(d['sec'],1))}</tbody>
    </table>
  </div>
</section>

<section id="kada" class="wrap kada">
  <div class="sec-head"><h2 style="grid-column:1/-1">この冊の科段</h2><span class="sub">このページのために立てた見出しを階層順に並べた。項目をクリックすると本文のその箇所へ移る</span></div>
  <details open><summary>科段を開く／閉じる</summary>
  <ol>{''.join(f'<li class="l1"><a href="#s{j}"><span class="n">{j}</span>{s["t"]}</a><span class="s" lang="sa">{s["sk"]}</span><ol>'+''.join(f'<li class="l2"><a href="#{b["id"]}"><span class="n">{j}.{m}</span>{b["t"]}</a></li>' for m,b in enumerate(s['b'],1))+'</ol></li>' for j,s in enumerate(d['sec'],1))}</ol>
  </details>
</section>
''')
    for j,s in enumerate(d['sec'],1):
        o.append(f'''
<section id="s{j}" class="wrap{' first' if j==1 else ''}">
  <div class="sec-head"><span class="sec-no">{j}</span><h2>{s['t']}{pill(s['p'])}</h2><span class="sub"><span class="ia" lang="sa">{s['sk']}</span> <span class="pg">{srng(s['b'])}</span> <a href="../bhamati_kadan.html#{kid}-{j}">科段 {no}.{j}</a></span></div>''')
        for m,b in enumerate(s['b'],1):
            tr=''.join(f'<p>{x}</p>' for x in b['tr'] if x.strip())
            ex='<div class="exp"><span class="lbl">解説</span>'+''.join(f'<p>{x}</p>' for x in b['ex'])+'</div>' if b['ex'] else ''
            nt=''.join(f'<p class="nt">{x}</p>' for x in b['nt'])
            o.append(f'''<div class="mula{' sutra' if b['k']=='M' else ''}" id="{b['id']}">
  <span class="ref">Bhāmatī <a class="cx" href="../bhamati_kadan.html#{kid}-{j}-{m}">科段 {no}.{j}.{m}</a> <span class="pgref">{rng(b)}</span></span>
  <p class="g">{pill(b['p'])} {b['t']}</p>
  <div class="src deva" lang="sa">{deva(b)}</div>
  <div class="tr">{tr}</div>
{ex}{nt}
</div>''')
        o.append('</section>')
    nxt=f'次の冊は「{PARTS[i]["title"]}」。' if i<N else f'次の冊（準備中）からは、{NEXT}{'の対訳' if END else 'の注釈'}に入る。'
    o.append(f'''
<footer class="wrap">
  <p><strong>テキストについて</strong>　原文は Advaita Sharada（Sringeri, <a href="{SITE}{'1-1' if not d['src'] else g['url']}/">{SITE}{'1-1' if not d['src'] else g['url']}/</a>、2027-01-01 取得）のデータを底本とし、<a href="https://gretil.sub.uni-goettingen.de/">GRETIL</a>（Sansknet Project 入力、CC BY-NC-SA 4.0）のデータとつき合わせて、くずれた所を直した。意味にかかわる直しは注に記した。引用符や空白のつけ方はそのつどそろえた。刊本とは照合していないので、引用のさいは刊本を確かめてほしい。</p>
  <p>和訳と解説はこのページのためにサンスクリットから作成した。{nxt}</p>
</footer>
</main>
<p class="bt-nav" style="font-family:'Zen Kaku Gothic New',sans-serif;font-size:.9rem;margin:1rem max(1rem,calc(50% - 23rem));padding:0;display:flex;justify-content:space-between;margin-top:2rem;margin-bottom:2rem">{f'<a href="part{i-1:02d}.html">← 第{i-1}冊</a>' if i>1 else '<span></span>'}<a href="index.html">目次</a>{f'<a href="part{i+1:02d}.html">第{i+1}冊 →</a>' if i<N else '<span></span>'}</p>
</body>
</html>
''')
    wr(f'bhamati_taiyaku/part{i:02d}.html','\n'.join(o))
assert used=={a for a,_ in EM},{a for a,_ in EM}-used
# ======== 対訳の目次 ========
IB=rd('vivarana_taiyaku/index.html')
rowsof=lambda k:''.join(f'<tr><td><a href="part{i:02d}.html">{i}</a></td><td><a href="part{i:02d}.html">{d["title"]}</a></td><td>{d["sub"]}</td><td>{d["n"]}</td><td>{srng([b for s in d["sec"] for b in s["b"] if b["k"]==d["src"]])}</td><td class="kdc"><a href="../bhamati_kadan.html#{d["kid"]}">{d["no"]}</a></td></tr>\n' for i,d in grp(k))
a0,z0=1,len(grp('')); span=lambda k:f'第{grp(k)[0][0]}冊' if len(grp(k))==1 else f'第{grp(k)[0][0]}–{grp(k)[-1][0]}冊'
wr('bhamati_taiyaku/index.html',head(IB,'Bhāmatī 対訳 — 目次',f'ヴァーチャスパティ・ミシュラ『バーマティー』の分冊対訳の目次。序論（附託の論）と{RN}{PT}の全文、第1–{N}冊を公開。')+f'''
</head>
<body>
<main>
<p class="back"><a href="../index.html#vacaspati">← 資料一覧</a>　｜　<a href="../bhamati_kadan.html">目次と詳しい科段</a>　｜　<a href="../bhamati_kaidai/index.html">図解</a></p>
<h1>Bhāmatī 対訳</h1>
<p class="lede">ヴァーチャスパティ・ミシュラ（9〜10世紀ごろ）『バーマティー』を、本文の順に分冊で対訳するものです。デーヴァナーガリーの原文、和訳、解説を並べています。シャンカラの『ブラフマ・スートラ注解』の全体への注釈で、不二一元論の二大学派の一つ「バーマティー学派」の名のもとになりました。もう一つの学派のもとになった書は<a href="../vivarana_taiyaku/index.html">『パンチャパーディカーヴィヴァラナ』</a>です。</p>
<p class="st"><b>公開状況</b>　序論（附託の論、アディヤーサ・バーシュヤへの注釈）の全文を{span('')}、第1規則「それから、それゆえ、ブラフマンの探究が」への注釈の全文を{span('1-3')}、第2規則「これの生まれなどが、そこから」への注釈の全文を{span('1-4')}、第3規則「聖典をもととするから」への注釈の全文を{span('1-5')}、第4規則「しかし、それは、一致しているから」への注釈の全文を{span('1-6')}、第5〜第11規則（「見た」とあるから）への注釈の全文を{span('1-7')}、第12〜第19規則（喜びから成るもの）への注釈の全文を{span('1-8')}、第20・第21規則（太陽の中の人）への注釈の全文を{span('1-9')}、第22規則（「虚空」）を{span('1-10')}、第23規則（「息」）を{span('1-11')}、第24〜第27規則（「光」）を{span('1-12')}、第28〜第31規則（「私は息である」）を{span('1-13')}、第1章第2節（全7論題、「心から成るもの」から「すべての人に宿る火」まで）を第32–40冊として、第1章第3節の全43規則（全13論題、「天と地を織りこむもの」から「眠りと死のときの自己」まで）を第41–64冊として公開しました。省いた所のない全文の訳です。このあと、{NEXT}から、順に公開していきます。全191論題の一覧は<a href="../bhamati_kadan.html">目次と詳しい科段</a>にあります。</p>
{''.join(f"""<h2>{span(k)}　{ht}</h2>
<table>
<thead><tr><th>冊</th><th>題</th><th>内容</th><th>段</th><th>範囲</th><th>科段</th></tr></thead>
<tbody>
{rowsof(k)}</tbody>
</table>
""" for k,ht in [('','序論：附託の論')]+[(k,g['h']) for k,g in sorted(G.items()) if k])}
<h2>テキストについて</h2>
<p class="lede">原文は、Advaita Sharada（Sringeri, <a href="{SITE}1-1/">{SITE}1-1/</a>、2027-01-01 取得）のデータを底本とし、<a href="https://gretil.sub.uni-goettingen.de/">GRETIL</a> のデータ（Sansknet Project 入力、CC BY-NC-SA 4.0）と全文をつき合わせて、くずれた所を直しました。意味にかかわる直しは、それぞれの段の注に記しました。「範囲」は刊本の頁ではなく、底本のデータを、序論と規則ごとに句点ごとに区切って数えた、文の番号です。刊本とは照合していません。</p>
</main>
</body>
</html>
''')
# ======== 科段 ========
KB=rd('vivarana_kadan.html')
AD={'1':('第1章 聖典の言葉の一致','समन्वयाध्यायः','ウパニシャッドの言葉が、そろってブラフマンを説いていることを示す章。','#f0c987'),
'2':('第2章 矛盾のないこと','अविरोधाध्यायः','ほかの伝承や学派、道理とぶつからないことを示す章。サーンキヤ・原子論・仏教・ジャイナ教などの批判をふくむ。','#a9d3c8'),
'3':('第3章 手だて','साधनाध्यायः','輪廻と離欲、ブラフマンと個我の本性、念想、知と祭式の関係を論じる章。','#bcc4ec'),
'4':('第4章 果報','फलाध्यायः','念想のしかた、死の過程、神々の道、解脱の姿を論じる章。','#e9b7a8')}
PD=[('1.1',3,13,'しるしのはっきりした聖句'),('1.2',14,20,'しるしのはっきりしない聖句（一）'),('1.3',21,33,'しるしのはっきりしない聖句（二）'),('1.4',34,41,'「未開展のもの」などの言葉'),
('2.1',1,13,'伝承と道理からの反論に答える'),('2.2',14,21,'ほかの学派の説をしらべる'),('2.3',22,38,'元素と個我についての聖句'),('2.4',39,47,'息と感官についての聖句'),
('3.1',1,6,'死んで、また生まれる道すじ'),('3.2',7,14,'夢と眠り、そしてブラフマンの本性'),('3.3',15,50,'念想をどう組み立てるか'),('3.4',51,67,'知と祭式、生活の段階'),
('4.1',1,14,'くりかえし、罪の消滅'),('4.2',15,25,'死ぬとき、何が起こるか'),('4.3',26,31,'神々の道'),('4.4',32,38,'解脱した者の姿')]
TOC={}
for l in open(here+'/toc.tsv',encoding='utf-8'):
    a,su,t,g=l.rstrip('\n').split('\t'); TOC[a]=(su,t,g)
size={k:len(v[1]) for k,v in S.items()}
def sk(k): return re.sub(r'/.*$','',re.sub(r'(विषय[ाःौ]*|मविषयः)\s*।?$','',S[k][0])).strip().replace('विषयाः','')
def first(b,n=7):
    w=clean(' '.join(u[1] for u in b['u'])).split()
    return html.escape(' '.join(w[:n])+(' …' if len(w)>n else ''),quote=False)
li=[];toc=[];jump=[]
# 序論
def tree(k,dl):
    """まとまり k の冊→節→段の入れ子。dl は冊の深さ"""
    x=[];tx=[]
    for i,d in grp(k):
        bs=[b for s in d['sec'] for b in s['b']]; r=srng([b for b in bs if b['k']==k]); kid=d['kid']; no=d['no']; f=f'bhamati_taiyaku/part{i:02d}.html'
        y=[]
        for j,s in enumerate(d['sec'],1):
            z=''.join(f'<li class="d{dl+2} leaf" id="{kid}-{j}-{m}"><div class="row"><span class="no">{no}.{j}.{m}</span><span class="tt">{tg(b["p"])}{b["t"]}</span><span class="sx"><a class="ja" href="{f}#{b["id"]}">対訳</a><span>{rng(b)}</span></span><span class="dv" lang="sa">{first(b)}</span></div></li>' for m,b in enumerate(s['b'],1))
            y.append(f'<li class="d{dl+1}" id="{kid}-{j}"><details open><summary><span class="no">{no}.{j}</span><span class="tt">{tg(s["p"])}{s["t"]}</span><span class="sx"><a class="ja" href="{f}#s{j}">対訳 第{i}冊</a><span>{srng(s["b"])}</span></span><span class="dv" lang="sa">{s["sk"]}</span></summary><ul>{z}</ul></details></li>')
        x.append(f'<li class="d{dl}" id="{kid}"><details open><summary><span class="no">{no}</span><span class="tt">{d["title"]}</span><span class="sx"><a class="ja" href="{f}">対訳 第{i}冊</a><span>{r}</span></span><span class="dv" lang="sa">{d["deva"]}</span></summary><p class="gi">{d["sub"]}。</p><ul>{"".join(y)}</ul></details></li>')
        tx.append(f'<section><h3><a href="#{kid}"><span>{no}　{d["title"]}</span><em>第{i}冊</em></a></h3><ul>'+''.join(f'<li><a href="#{kid}-{j}"><span>{no}.{j}　{s["t"]}</span><em>{srng(s["b"])}</em></a></li>' for j,s in enumerate(d['sec'],1))+'</ul></section>')
        jump.append((kid,f'{no} {d["title"]}'))
    return x,tx
x,tx=tree('',2)
li.append(f'<li class="d1" id="k0"><details open><summary><span class="no">0</span><span class="tt">序論：附託（アディヤーサ）の論</span><span class="sx"><span>全文対訳あり</span></span><span class="dv" lang="sa">अध्यासभाष्यव्याख्या</span></summary><p class="gi">『ブラフマ・スートラ』の規則に入る前の、シャンカラの名高い序文への注釈。なぜ、人は自分を取りちがえるのか。附託とは何か。</p><ul>{"".join(x)}</ul></details></li>')
toc.append('<h2>序論　附託の論</h2><div class="tocg">'+''.join(tx)+'</div>')
TREE={k:tree(k,3+1) for k in SRCS if k}
parts=[];subs=[];tot=sum(size.values());pos=0
a=size['1-1']+size['1-2']; parts.append(['k0','序論',0,a/tot*100,f'{len(grp(""))}冊・全文対訳','#d8c3e6']); subs.append(['k0','序論',0,a/tot*100,'附託の論','#d8c3e6','k0']); pos=a
for ad,(at,ask,ag,col) in AD.items():
    st=pos; w=[]; tw=[]
    for pid,lo,hi,pt in [p for p in PD if p[0][0]==ad]:
        ps=pos; ks=[f'{ad}-{n}' for n in range(lo,hi+1)]; kid='k'+pid.replace('.','-')
        y=[];ty=[]
        for m,k in enumerate(ks,1):
            su,t,g=TOC[k]; pos+=size[k]
            if k in TREE: y.append(f'<li class="d3" id="{kid}-{m}"><details open><summary><span class="no">{pid}.{m}</span><span class="tt">{t}</span><span class="sx"><span>規則 {pid}.{su}　{'対訳あり（途中まで）' if k in END else '全文対訳あり'}</span></span><span class="dv" lang="sa">{sk(k)}</span></summary><p class="gi">{g}</p><ul>{"".join(TREE[k][0])}</ul></details></li>')
            else: y.append(f'<li class="d3 leaf" id="{kid}-{m}"><div class="row"><span class="no">{pid}.{m}</span><span class="tt">{t}</span><span class="sx"><span>規則 {pid}.{su}</span></span><span class="dv" lang="sa">{sk(k)}</span></div><p class="gi">{g}</p></li>')
            ty.append(f'<li><a href="#{kid}-{m}"><span>{pid}.{m}　{t}</span><em>{su}</em></a></li>')
        w.append(f'<li class="d2" id="{kid}"><details open><summary><span class="no">{pid}</span><span class="tt">{pt}</span><span class="sx"><span>{len(ks)}論題</span></span><span class="dv" lang="sa">{["प्रथमः","द्वितीयः","तृतीयः","चतुर्थः"][int(pid[2])-1]} पादः</span></summary><ul>{"".join(y)}</ul></details></li>')
        tw.append(f'<section><h3><a href="#{kid}"><span>{pid}　{pt}</span><em>規則</em></a></h3><ul>{"".join(ty)}</ul></section>')
        subs.append([kid,pid,round(ps/tot*100,3),round(pos/tot*100,3),pt,col,'k'+ad]); jump.append((kid,f'{pid} {pt}'))
    li.append(f'<li class="d1" id="k{ad}"><details open><summary><span class="no">{ad}</span><span class="tt">{at}</span><span class="sx"><span>規則 {ad}.1–{ad}.4</span></span><span class="dv" lang="sa">{ask}</span></summary><p class="gi">{ag}</p><ul>{"".join(w)}</ul></details></li>')
    for k in TREE:
        if k.split('-')[0]==ad: toc.append(f'<h2>{G[k]["t"]}（{G[k]["no"]}）　{TOC[k][1]}</h2><div class="tocg">{"".join(TREE[k][1])}</div>')
    toc.append(f'<h2>{at}</h2><div class="tocg">{"".join(tw)}</div>')
    parts.append(['k'+ad,at.split()[0],round(st/tot*100,3),round(pos/tot*100,3),at.split()[1],col])
parts[0][2:4]=subs[0][2:4]=[0,round(a/tot*100,3)]
assert abs(pos-tot)<1
nblk=len(allb); nsec=sum(len(d['sec']) for d in PARTS)
scr=KB[KB.rindex('<script>'):KB.rindex('</script>')]
scr=re.sub(r'\{const parts=.*?\n',lambda m:'{const parts='+json.dumps(parts,ensure_ascii=False)+',sub='+json.dumps(subs,ensure_ascii=False)+';\n',scr,count=1)
bar=KB[KB.index('<div class="bar">'):KB.index('<nav class="jump"')]
wr('bhamati_kadan.html',head(KB,'Bhāmatī 目次・詳しい科段','ヴァーチャスパティ・ミシュラ『バーマティー』の目次と詳しい科段。序論（附託の論）と全191論題の一覧。序論と第1章第1節・第2節は段落ごとの見出しまで入れ子で示し、対訳へリンクする。')+f'''
<style>.rw{{grid-template-columns:4em minmax(0,1fr) 13em}}</style>
</head>
<body>
<header><div class="w">
<p class="crumb"><a href="index.html#vacaspati">← 資料一覧</a>　｜　<a href="bhamati_taiyaku/index.html">対訳</a>　｜　<a href="bhamati_kaidai/index.html">図解</a>　｜　<a href="vivarana_kadan.html">もう一つの学派の書『ヴィヴァラナ』</a></p>
<h1>Bhāmatī<span class="dv" lang="sa">भामती</span></h1>
<p class="lede">ヴァーチャスパティ・ミシュラ（Vācaspatimiśra、9〜10世紀ごろ）『バーマティー』の目次と詳しい科段です。シャンカラの『ブラフマ・スートラ注解』の全体に付けられた注釈で、序論と、4章16節・全191論題から成ります。序論（附託の論）と第1章第1節・第2節{PT}は、段落ごとの見出し（あわせて{nblk}項）まで入れ子にして、対訳の該当箇所へリンクしています。第1章第4節から後は、いまのところ論題の一覧で、対訳を公開するごとに、詳しい科段を加えていきます。</p>
<p class="src">底本：Advaita Sharada（Sringeri）のデータ。論題の区切りと原語の名はこのデータによる。規則の番号は GRETIL のデータと、広く行われている数え方による。題と説明はこのページのために立てたもの。</p>
<div class="map"><div class="lab" id="l0"></div><div class="tier" id="t1"></div><div class="tier sub" id="t2"></div><div class="lab" id="lb"></div><div id="rows"></div>
<p class="cap">帯の幅は本文の文字数に比例。上の段は章、下の段は節（パーダ）。序論は全体の約{round(a/tot*100)}％</p></div>
</div></header>
{bar}<nav class="jump" aria-label="大きな節へ移動">{''.join(f'<a href="#{k}">{t}</a>' for k,t in jump)}</nav>
</div></div>
<main class="w">
<section class="toc" id="toc">{''.join(toc)}</section>
<h2 class="kh">詳しい科段</h2>
<div class="key"><span><span class="tg p">反論</span>論敵の主張・予想される反論</span><span><span class="tg s">定説</span>著者の答え</span><span>印のない項は、両方を含む項や、著者の地の説明</span></div>
<ul id="tree">{''.join(li)}</ul>
<div class="foot"><p>「文」の番号は、刊本の頁ではなく、底本のデータを、序論と規則ごとに句点ごとに区切って数えたものです。第1章第4節から後の右端の番号は『ブラフマ・スートラ』の規則の番号で、版によって一つ二つずれることがあります。</p>
<p>第1章第4節から後の説明は、『ブラフマ・スートラ』の論題をシャンカラの解釈に沿って短く紹介したもので、『バーマティー』の本文をすべて読んだうえでの要約ではありません。対訳を進めながら改めていきます。</p>
<p>テキスト：<a href="{SITE}1-1/">Advaita Sharada</a>（2027-01-01 取得）、<a href="https://gretil.sub.uni-goettingen.de/">GRETIL</a>（CC BY-NC-SA 4.0）。刊本とは照合していません。</p></div>
</main>
{scr}</script>
</body>
</html>
''')
# ======== 図解 ========
ZB=rd('vivarana_kaidai/zu02.html').replace('</style>','.tw+p,.tw+.caveat,.tw+.qa,.tw+.pv,.fig+p,.hint+p,.hint+.tw,.hint+.qa,.grid2+.qa,.flow+.qa,.grid2+.tw,.flow+.steps,.flow+.caveat,.flow+.pv,.flow+.note,.grid2+p,.caveat+p,.grid2+.note,.grid2+.caveat{margin-top:14px}td .yes,td .no{white-space:nowrap}</style>',1); ZI=rd('pancapadika_kaidai/index.html')
zs=sorted(glob.glob(here+'/zu*.html')); Z=[]
for p in zs:
    t=open(p,encoding='utf-8').read(); m=dict(re.findall(r'^#(\w+) (.*)$',t,re.M)); m['body']=re.sub(r'^#\w+ .*\n','',t,flags=re.M); m['f']=os.path.basename(p); Z.append(m)
def lk(s): return re.sub(r'\[\[(\d+)(?: b(\d+))?\]\]',lambda m:f'<a href="../bhamati_taiyaku/part{int(m[1]):02d}.html{"#b"+m[2] if m[2] else ""}">第{m[1]}冊{" b"+m[2] if m[2] else ""}</a>',s)
for i,m in enumerate(Z,1):
    for q in re.findall(r'\[\[(\d+) b(\d+)\]\]',m['body']): assert 1<=int(q[1])<=PARTS[int(q[0])-1]['n'],q
    secs=re.split(r'^@ ',m['body'],flags=re.M)[1:]; out=[];nav=[]
    for j,s in enumerate(secs):
        hd,bd=s.split('\n',1); sid,ht=hd.split(' ',1); nav.append((sid,ht))
        out.append(f'<section class="band{" alt" if j%2 else ""}" id="{sid}"><div class="in"><h2>{ht}</h2>\n{lk(bd.strip())}</div></section>')
    prev=f'<a href="{zu(i-1)}" style="color:var(--saf)">← 図解{i-1}</a>' if i>1 else ''
    nx=f'<a href="{zu(i+1)}" style="color:var(--saf)">図解{i+1} →</a>' if i<len(Z) else ''
    wr(f'bhamati_kaidai/{m["f"]}',head(ZB,f'図解{i}　{m["title"]}｜Bhāmatī',f'『バーマティー』の図解{i}。{m["sub"]}')+f'''
</head>
<body>
<header class="band hero"><div class="in">
<p class="kd-site"><a href="index.html">← 図解の目次</a>　｜　<a href="../bhamati_taiyaku/index.html">対訳</a>　｜　<a href="../bhamati_kadan.html">目次と詳しい科段</a>　｜　<a href="../index.html#vacaspati">資料一覧</a></p>
<h1>{m["title"]}</h1>
<p class="lead">{m["lead"]}</p>
<nav class="nav" aria-label="このページの節">{''.join(f'<a href="#{a}">{b}</a>' for a,b in nav)}</nav>
</div></header>

{chr(10).join(out)}

<footer class="band"><div class="in"><p class="note">{PARTS[i-1]["g"]["t"].replace("・附託の論","（附託の論）")}の注釈、対訳{m["rng"]}。「第1冊 b3」などの印は、対訳の該当箇所へのリンクです。図と表は、このページのために作ったもので、原典にはありません。</p>
<p class="kd-site" style="display:flex;gap:16px;flex-wrap:wrap">{prev}<a href="index.html" style="color:var(--saf)">図解の目次</a>{nx}</p></div></footer>
</body>
</html>
''')
zrow=''.join(f'<tr><td><a href="{m["f"]}">{i}</a></td><td><a href="{m["f"]}">{m["title"]}</a></td><td>{m["rng"]}</td><td>{m["sub"]}</td></tr>\n' for i,m in enumerate(Z,1))
wr('bhamati_kaidai/index.html',head(ZI,'Bhāmatī の図解','『バーマティー』の議論を図と表で整理したページの目次。').replace('td{white-space:nowrap}td:nth-child(2),td:nth-child(5){white-space:normal}','td{white-space:nowrap}td:nth-child(2),td:nth-child(4){white-space:normal}')+f'''</head>
<body><main>
<p class="crumb"><a href="../index.html#vacaspati">← 資料一覧</a>　｜　<a href="../bhamati_taiyaku/index.html">対訳</a>　｜　<a href="../bhamati_kadan.html">目次と詳しい科段</a></p>
<h1>Bhāmatī の図解</h1>
<p>ヴァーチャスパティ・ミシュラ（Vācaspatimiśra）『バーマティー』の議論を、図と表で整理したものです。本文にある「第1冊 b3」などの印は、対訳の該当箇所へのリンクです。いまは序論（附託の論）と{RN}{PT}の分を公開しています。対訳の進みに合わせて加えていきます。</p>
<div class="tw"><table>
<thead><tr><th>#</th><th>題</th><th>対訳</th><th>主な内容</th></tr></thead>
<tbody>
{zrow}</tbody></table></div>
</main></body></html>
''')
print('parts',N,'sections',nsec,'blocks',nblk,'zu',len(Z),'topics',len(TOC))
