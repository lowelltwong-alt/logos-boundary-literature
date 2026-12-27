# Source for catalog.json (T816). Edit here, then run: python build_catalog.py
import json
I=[]
def add(id,title,group,prio,rc,fetch,holder="",why="",terms_url="",terms_note="",sub=None,revision=1):
    I.append(dict(id=id,revision=revision,title=title,group=group,priority=prio,rights_class=rc,holder=holder,why=why,
      terms_url=terms_url,terms_note=terms_note,nas_subdir=sub or f"manuscript_images/{group}",fetch=fetch))
ia=lambda *ids: {"kind":"ia","identifiers":list(ids)}
def ias(q,n=50,exclude=()): return {"kind":"ia_search","query":q,"max_items":n,"exclude":list(exclude)}
LK=lambda note: {"kind":"lookup","note":note}
MAN_NOTE="The owner downloads by hand with the site's own buttons into 20_restricted/manuscript_images/manual/<id>/; the crawler copies the files here and writes the custody record. The inbox is never changed."
MAN=lambda host,url,**kw: dict({"kind":"manual","host":host,"source_url":url,"note":MAN_NOTE},**kw)
IAT="https://archive.org/about/terms.php"
PDF="Published before 1930: public domain in the US. Library scan on archive.org."
# ---------- P1 Greek Bible witnesses (photographic facsimiles = full codices) ----------
add("sinaiticus_lake_nt_1911","Codex Sinaiticus, New Testament: Lake photographic facsimile (1911)","greek_bible",1,"open",
    ia("per_the-ancient-biblical-manuscripts_codex-sinaiticus-new-te_helen-and-kirsopp-lake"),"British Library, Add MS 43725 (photos: K. and H. Lake, Oxford 1911)",
    "The oldest complete New Testament (4th c.). Full-page photographs.",IAT,PDF)
add("sinaiticus_lake_ot_1922","Codex Sinaiticus, Old Testament: Lake photographic facsimile (1922)","greek_bible",1,"open",
    ia("per_the-ancient-biblical-manuscripts_codex-sinaiticus-the-ol_helen-and-kirsopp-lake"),"National Library of Russia and British Library (photos: K. and H. Lake, Oxford 1922)",
    "Sinaiticus' Septuagint leaves in St Petersburg.",IAT,PDF)
add("sinaiticus_bl_iiif","Codex Sinaiticus, British Library leaves (Add MS 43725): colour IIIF images","greek_bible",1,"open",
    {"kind":"iiif","manifests":["https://bl.digirati.io/iiif/ark:/81055/man_10000052.0x000001","https://bl.digirati.io/iiif/ark:/81055/man_10000055.0x000001"]},
    "British Library","Modern colour photos of the 347 London leaves (most of the codex), back online after the 2023 cyber-attack.",
    "https://bl.digirati.io/iiif/ark:/81055/man_10000055.0x000001","BL manifest: 'Usage terms: Public Domain in most countries other than the UK.' Pages offer visible and raking light; the crawler takes visible light.",revision=2)
add("sinaiticus_tischendorf_1862","Codex Sinaiticus Petropolitanus: Tischendorf facsimile edition (1862)","greek_bible",2,"open",
    ia("india.history.resource.100453","india.history.resource.100454","india.history.resource.100455","india.history.resource.100458","india.history.resource.100476"),
    "Tischendorf, St Petersburg (Digital Library of India scans on archive.org)",
    "The first edition, made by the codex's discoverer.",IAT,PDF+" The five DLI scans now carry PDFs and JP2 zips (checked 2026-12-20).",revision=2)
add("sinaiticus_online","Codex Sinaiticus Project: full colour images of all four holders","greek_bible",2,"permission_needed",LK("codexsinaiticus.org serves tiles only; ask the British Library for a personal copy"),
    "British Library, Leipzig University Library, St Catherine's Monastery, National Library of Russia",
    "Best modern colour images of every surviving leaf.","https://codexsinaiticus.org/en/copyright.aspx",
    "Terms allow non-commercial personal and educational use, but the site offers no download; bulk scraping would go beyond viewing. Ask first.")
add("alexandrinus_bm_1909","Codex Alexandrinus: British Museum reduced photographic facsimile (1909-1957)","greek_bible",1,"open",
    ia("codexalexandrinu01unse","codexalexandrin02unknuoft"),"British Library, Royal MS 1 D V-VIII",
    "5th-c. Greek Bible; key Septuagint and Revelation witness.",IAT,"1909 parts are public domain. Check later parts' dates before any use beyond personal study.")
add("alexandrinus_thompson_1879","Codex Alexandrinus: Thompson full-size photographic facsimile (1879-1883)","greek_bible",2,"open",
    ia("codex-alexandrinus"),"British Museum","Full-size photographs.",IAT,PDF)
add("vaticanus_phototypic","Codex Vaticanus (Vat. gr. 1209): phototypic facsimile editions (1889-1907)","greek_bible",1,"open",
    LK("Not on archive.org. Look on HathiTrust (full view) or Google Books for the 1889-90 and 1904-07 phototypic editions"),
    "Biblioteca Apostolica Vaticana","4th-c. Greek Bible; with Sinaiticus the backbone of the critical text.",IAT,PDF)
add("vaticanus_digivatlib","Codex Vaticanus: DigiVatLib colour images","greek_bible",1,"permission_needed",
    {"kind":"lookup","manifest":"https://digi.vatlib.it/iiif/MSS_Vat.gr.1209/manifest.json"},"Biblioteca Apostolica Vaticana",
    "Modern colour images of Vaticanus.","https://www.vatlib.it/en/information-for-readers/photographic-reproductions.html",
    "Library terms forbid copying or duplicating its images. Ask for a personal-study copy.")
add("p75_hanna_vatican","Papyrus 75 (Hanna Papyrus 1, Luke and John, c. 200)","greek_bible",1,"permission_needed",
    LK("DigiVatLib Pap.Hanna.1(Mater.Verbi)"),"Biblioteca Apostolica Vaticana","Earliest Luke; very close to Vaticanus.",
    "https://www.vatlib.it/en/information-for-readers/photographic-reproductions.html","Same Vatican terms.")
add("bezae_1899","Codex Bezae: Cambridge photographic facsimile (1899)","greek_bible",1,"open",ia("codexbezaecantab01univ","codexbezaecantab02univ"),
    "Cambridge University Library, MS Nn.2.41","5th-c. Greek-Latin Gospels and Acts; chief 'Western' witness.",IAT,PDF)
add("bezae_cudl","Codex Bezae: Cambridge Digital Library colour images","greek_bible",2,"personal_use",
    {"kind":"iiif","manifests":["https://cudl.lib.cam.ac.uk/iiif/MS-NN-00002-00041"]},"Cambridge University Library",
    "Modern colour images.","https://cudl.lib.cam.ac.uk/terms","CC BY-NC 3.0 per Cambridge Digital Library.")
add("washington_facsimiles","Freer (Washington) manuscripts: photographic facsimiles (1910-1927)","greek_bible",1,"open",
    ia("facsimileofwashi01sand","facsimileofwashi02sand","FacsimileWashin00Free","facsimileofwashi0000unse","PhotographsWash00Swai"),
    "Freer Gallery, Smithsonian","Codex W (Gospels, with the Freer logion), Deuteronomy-Joshua, Psalms, Minor Prophets.",IAT,PDF)
add("washington_smithsonian","Codex Washingtonianus: Smithsonian colour images (373)","greek_bible",2,"personal_use",
    LK("si.edu object fsg_F1906.274; image service ids.si.edu, needs an image list"),"National Museum of Asian Art, Smithsonian",
    "Modern colour images of W.","https://www.si.edu/termsofuse","Smithsonian marks 'usage conditions apply' (personal, educational, non-commercial use). One IIIF manifest per image (FS-7127_01...FS-7164_xx); the 1912 facsimile above already gives a full copy.")
add("bm_biblical_facsimiles_1900","Kenyon, Facsimiles of Biblical Manuscripts in the British Museum (1900)","greek_bible",2,"open",
    ia("FacsimilesOfBiblicalManuscripts"),"British Museum","Plates of key Greek, Latin, Hebrew, Syriac and English Bible manuscripts.",IAT,PDF)
add("bnf_greek_facsimiles_omont","Omont, facsimiles of the oldest Greek manuscripts in the Bibliotheque nationale","greek_bible",2,"open",
    ia("facsimilsdema00bibl"),"BnF","Plates incl. Codex Ephraemi and Claromontanus.",IAT,PDF)
add("chester_beatty_papyri_cbl","Chester Beatty biblical papyri (P45, P46, P47, Septuagint papyri): Chester Beatty viewer","greek_bible",1,"personal_use",
    MAN("Chester Beatty viewer (viewer.cbl.ie)","https://viewer.cbl.ie/",note="robots.txt disallows crawling, so the owner saves images by hand with the viewer's download button. "+MAN_NOTE,manifests=[f"https://viewer.cbl.ie/viewer/api/v1/records/{r}/manifest/" for r in
     ["BP_I_f_27","BP_I_ff_3-4","BP_I_f_23","BP_I_f_7","BP_I_f_6","BP_II_f_15","BP_II_f_20","BP_II_f_30","BP_II_f_50","BP_II_f_80","BP_II_f_90",
      "BP_III","BP_IV","BP_V","BP_VI","BP_VII_ff_25_88","BP_VII_f_66","BP_VIII","BP_IX","BP_X","BP_XI_f_1","BP_XII","BP_XIV"]]),
    "Chester Beatty, Dublin","The earliest Gospels-Acts (P45), Pauline letters (P46) and Revelation (P47) codices, c. 200-250.",
    "https://chesterbeatty.ie/about/copyright-2/","CBL: images of out-of-copyright objects are CC BY 4.0, credit 'Chester Beatty'. viewer.cbl.ie's robots.txt disallows automated access, so the owner saved each record's 'Manuscript: PDF' by hand (292 PDFs, BP I-XII, 2026-12-14).")
add("chester_beatty_kenyon_1933","Kenyon, The Chester Beatty Biblical Papyri, plates volumes (1933-1958)","greek_bible",2,"personal_use",
    LK("Every archive.org copy (chesterbeattybib0000fred, chesterbeattybib0000unse_*) is lending-library only, so not downloadable. The CBL viewer images (chester_beatty_papyri_cbl) cover the same papyri."),"Emery Walker / Chester Beatty",
    "Photographic plates of the whole Chester Beatty collection.",IAT,"Published 1933-58; may still be in copyright. Personal study only.")
add("michigan_p46","Papyrus 46, Michigan leaves (Pauline letters)","greek_bible",1,"open",
    MAN("University of Michigan Library (quod.lib.umich.edu/e/epistles)","https://quod.lib.umich.edu/e/epistles"),
    "University of Michigan Library","30 leaves of the oldest Pauline corpus.","https://www.lib.umich.edu/collections/collecting-areas/special-collections-and-archives/papyrology-collection",
    "UMich: 'These materials are in the public domain' (Public Domain Mark). The site blocks automated download; the owner saved 60 largest JPEGs by hand (P. Mich. inv. 6238, 2026-12-14).")
add("ephraemi_gallica","Codex Ephraemi Rescriptus (BnF Grec 9): Gallica images","greek_bible",1,"personal_use",{"kind":"manual","host":"Gallica (Bibliotheque nationale de France)","source_url":"https://gallica.bnf.fr/ark:/12148/btv1b8470433r","note":"Gallica refuses automated clients; the owner downloads the PDF by hand into 20_restricted/manuscript_images/manual and it is filed here."},
    "Bibliotheque nationale de France","5th-c. palimpsest Greek Bible.","https://gallica.bnf.fr/edit/und/conditions-dutilisation-des-contenus-de-gallica",
    "Gallica: non-commercial reuse is free.")
add("claromontanus_gallica","Codex Claromontanus (BnF Grec 107): Gallica images","greek_bible",2,"personal_use",
    MAN("Gallica (Bibliotheque nationale de France)","https://gallica.bnf.fr/",note="Gallica refuses automated clients; the ark is recorded in the owner's SOURCE.txt. "+MAN_NOTE),
    "Bibliotheque nationale de France","6th-c. Greek-Latin Pauline letters.","https://gallica.bnf.fr/edit/und/conditions-dutilisation-des-contenus-de-gallica","Gallica: non-commercial reuse is free.")
add("sangallensis_1395_vulgate","Cod. Sang. 1395: the oldest Vulgate Gospels fragments (St. Gallen, 5th c.): e-codices","versions",2,"personal_use",
    {"kind":"iiif","manifests":["https://www.e-codices.unifr.ch/metadata/iiif/csg-1395/manifest.json"]},"Stiftsbibliothek St. Gallen",
    "Fragments of Jerome's Vulgate Gospels written in Italy within decades of the translation (c. 410-420), plus later fragments bound with them.",
    "https://e-codices.ch/en/info/terms","e-codices: CC BY-NC (non-commercial use free).",sub="manuscript_images/versions")
add("sangallensis_delta","Codex Sangallensis 48 (Delta 037): e-codices","greek_bible",3,"personal_use",
    {"kind":"iiif","manifests":["https://www.e-codices.unifr.ch/metadata/iiif/csg-0048/manifest.json"]},"Stiftsbibliothek St. Gallen",
    "9th-c. Greek-Latin Gospels.","https://e-codices.ch/en/info/terms","e-codices: CC BY-NC (non-commercial use free).")
for bid,code,label in (("p66","1072205287","Papyrus Bodmer II (P66, John, c. 200)"),("p72_jude","1072205366","Bodmer composite codex incl. P.Bodmer VII (P72, Jude)")):
    add("bodmer_"+bid,label+": Bodmer Lab images","greek_bible",1,"personal_use",
        {"kind":"url_template","template":"https://iiif.hedera.unige.ch/iiif/2/bodmerlab/%s/%s_{n:03d}.jpg/full/full/0/default.jpg"%(code,code),"start":1,"max":600,"stop_after":4},
        "Fondation Martin Bodmer (Bodmer Lab, University of Geneva)","Among the earliest near-complete New Testament books.",
        "https://bodmerlab.unige.ch/constellations/papyri/barcode/"+code,"Bodmer Lab: contents under CC BY-NC 4.0 unless stated otherwise. Image file numbering is inferred; the crawler probes it.")
add("bodmer_other","Other Bodmer biblical papyri (P74 Acts, Psalms, Septuagint)","greek_bible",2,"personal_use",LK("Bodmer Lab barcodes for P.Bodmer XVII and others"),
    "Fondation Martin Bodmer","","https://bodmerlab.unige.ch/constellations/papyri","CC BY-NC 4.0.")
add("p52_rylands","P52, St John fragment (John 18)","greek_bible",2,"personal_use",
    {"kind":"iiif","manifests":["https://www.digitalcollections.manchester.ac.uk/iiif/MS-GREEK-P-00457"]},"University of Manchester, John Rylands Library",
    "Often called the oldest New Testament fragment.","https://www.digitalcollections.manchester.ac.uk/view/MS-GREEK-P-00457","Manchester Digital Collections: typically CC BY-NC 4.0.")
add("marchalianus_vatican","Codex Marchalianus (Vat. gr. 2125, Septuagint Prophets with Hexaplaric notes)","greek_bible",3,"permission_needed",
    {"kind":"lookup","manifest":"https://digi.vatlib.it/iiif/MSS_Vat.gr.2125/manifest.json"},"Biblioteca Apostolica Vaticana","Key witness to Origen's Hexapla.",
    "https://www.vatlib.it/en/information-for-readers/photographic-reproductions.html","Vatican terms: no copying without permission.")
add("csntm_collection","CSNTM digital images of hundreds of New Testament manuscripts","greek_bible",2,"permission_needed",LK("manuscripts.csntm.org"),
    "Center for the Study of New Testament Manuscripts","The largest single set of NT manuscript photos (majuscules and minuscules).",
    "https://new.csntm.org/terms-of-use-copyright/","Viewing for research is allowed; other use needs permission from CSNTM (manuscripts@csntm.org) and the owning library.")
add("ntvmr_munster","INTF NT.VMR images (Munster)","greek_bible",3,"permission_needed",LK("ntvmr.uni-muenster.de"),"INTF Munster",
    "Images and transcriptions for most Greek NT manuscripts.","https://ntvmr.uni-muenster.de/","No bulk-download licence found; ask.")
# ---------- P1 Hebrew Bible ----------
add("leningrad_codex","Leningrad Codex (B19a), the oldest complete Hebrew Bible","hebrew_bible",1,"permission_needed",LK("no openly licensed full image set"),
    "National Library of Russia, St Petersburg","Basis of BHS/BHQ and most modern Hebrew Bibles.","",
    "Only the 1998 Eerdmans facsimile and copyrighted photo sets exist. Ask the library; otherwise buy the facsimile.")
add("leningrad_codex_wsrp","Leningrad Codex: full colour photographs (Zuckerman / West Semitic Research, 1990) on archive.org","hebrew_bible",1,"personal_use",
    ia("Leningrad_Codex_Color_Images"),"National Library of Russia (photos: West Semitic Research Project)","Every page of the oldest complete Hebrew Bible.",
    "https://archive.org/details/Leningrad_Codex_Color_Images","The uploader marks it public domain (PD-Art reasoning). The photographer's own terms are not published, so this is kept as personal study only in 20_restricted.")
add("aleppo_codex","Aleppo Codex","hebrew_bible",1,"permission_needed",LK("aleppocodex.org"),"Ben-Zvi Institute / Israel Museum",
    "The Masoretic model codex of Aharon ben Asher (10th c.).","http://www.aleppocodex.org/","Images copyright Ben-Zvi Institute; ask.")
add("london_codex_or4445","London Codex of the Pentateuch (BL Or 4445, c. 925-950): OPenn master images","hebrew_bible",1,"open",
    {"kind":"http_index","index_url":"https://openn.library.upenn.edu/Data/0047/or_4445/data/master/","pattern":"\\.(jpe?g|tiff?)$"},
    "British Library (mirror: OPenn, University of Pennsylvania)","One of the oldest Masoretic Pentateuch codices, with full Masorah.",
    "https://openn.library.upenn.edu/Data/0047/html/or_4445.html","OPenn: 'free of known copyright restrictions and in the public domain' (Public Domain Mark).")
add("openn_bl_hebrew","British Library Hebrew Bible codices on OPenn: Gaster Bibles (10th c.), 12th-13th c. Bibles, King's Bible, Lisbon Bible","hebrew_bible",2,"open",
    {"kind":"http_index","index_urls":[f"https://openn.library.upenn.edu/Data/0047/{m}/data/master/" for m in ['or_9879', 'or_9880', 'or_9881', 'or_9882', 'add_ms_21161', 'add_ms_4708', 'add_ms_9403', 'or_11016', 'arundel_or_2', 'harley_ms_5710', 'harley_ms_5711', 'kings_ms_1', 'add_ms_15250', 'or_2626']],"pattern":"\\.(jpe?g|tiff?)$"},
    "British Library via OPenn","The earliest Masoretic codices in London after Or 4445, plus fine medieval Bibles. About 70 more Bible MSS are listed at openn.library.upenn.edu/html/0047.html.","https://openn.library.upenn.edu/html/collections.html","Public Domain Mark.")
add("cairo_codex_prophets","Cairo Codex of the Prophets (Moshe ben Asher)","hebrew_bible",2,"permission_needed",LK("CSIC simurg.csic.es photo archive"),
    "Karaite community, Cairo; photos CSIC Madrid","Masoretic Prophets codex, colophon 895/6.","https://biblioteca.cchs.csic.es/Codice-Profetas-Cairo/en/",
    "Photographs (c) CSIC; viewing allowed, bulk copy needs CSIC permission.")
add("dss_leon_levy","Dead Sea Scrolls: Leon Levy Digital Library","hebrew_bible",1,"permission_needed",LK("deadseascrolls.org.il"),"Israel Antiquities Authority",
    "Biblical scrolls 1,000 years older than the medieval codices.","https://www.deadseascrolls.org.il/terms",
    "All rights reserved; single copies for private use only. Request already drafted in 'Plan a local Logos archive for the NAS'.")
add("dss_israel_museum","Dead Sea Scrolls: Israel Museum (Great Isaiah Scroll and others)","hebrew_bible",1,"permission_needed",LK("dss.collections.imj.org.il"),
    "The Israel Museum, Jerusalem","The complete Great Isaiah Scroll (1QIsa-a).","http://dss.collections.imj.org.il/","Reuse restricted; ask.")
add("cairo_genizah_biblical","Cairo Genizah biblical fragments (Taylor-Schechter): Cambridge Digital Library","hebrew_bible",3,"personal_use",
    LK("CUDL collection 'genizah' filtered to biblical fragments; build manifest list"),"Cambridge University Library",
    "Pre-Masoretic and Masoretic fragments, Palestinian/Babylonian vocalisation.","https://cudl.lib.cam.ac.uk/terms","CC BY-NC 3.0.")
add("nash_papyrus_cudl","Nash Papyrus (Decalogue and Shema, 2nd c. BC)","hebrew_bible",2,"personal_use",
    {"kind":"iiif","manifests":["https://cudl.lib.cam.ac.uk/iiif/MS-OR-00233"]},"Cambridge University Library, Or. 233",
    "Oldest Hebrew biblical text known before Qumran.","https://cudl.lib.cam.ac.uk/terms","CC BY-NC 3.0.")
add("biblia_rabbinica_1524","Second Rabbinic Bible (Bomberg, Venice 1524-25)","hebrew_bible",2,"open",
    ias('(title:("biblia rabbinica") OR title:("mikraot gedolot")) AND date:[1517 TO 1526]',10),"Daniel Bomberg, Venice",
    "Jacob ben Chayyim's edition; the Masoretic text behind the KJV.",IAT,"Public domain (1525).")
add("ginsburg_facsimiles_1898","Ginsburg, facsimiles of manuscripts of the Hebrew Bible (1897-98)","hebrew_bible",3,"open",
    LK("Ginsburg 1897-98 facsimiles: not found on archive.org yet"),"","Plates of key Masoretic manuscripts.",IAT,PDF)
# ---------- versions ----------
add("peshitta_ambrosianus","Codex Ambrosianus (Peshitta OT): Ceriani photolithographic facsimile (1876-83)","versions",2,"open",
    ia("translatiosyrape12unse","codexsyrohexapla00unse"),"Biblioteca Ambrosiana B.21 inf.","The key 6th-7th c. Syriac Old Testament, plus Ceriani's 1874 Syro-Hexapla facsimile.",IAT,PDF)
add("codex_argenteus_1927","Codex Argenteus (Gothic Gospels): Uppsala phototypic facsimile (1927)","versions",2,"link_only",
    LK("The 1927 facsimile is not on archive.org; the old search matched an unrelated museum photo (arkivkopia.se-digmus-olm-OLM-1924.53.H-1), left on the NAS but no longer counted. The owner saved the 1927 facsimile from Alvin by hand; it is filed under codex_argenteus_uppsala."),
    "Uppsala University Library","Wulfila's 4th-c. Gothic Bible.",IAT,PDF,revision=2)
add("codex_argenteus_uppsala","Codex Argenteus: Uppsala digital images","versions",3,"open",MAN("Alvin portal, Uppsala University Library","https://www.alvin-portal.org/"),
    "Uppsala University Library","Includes the complete 1927 phototype facsimile (Alvin record 173610, 958-page PDF).","https://creativecommons.org/publicdomain/mark/1.0/","Alvin record 173610: 'Public Domain Mark (No Known Copyright)'. Saved by hand from the record's 'PDF: Fulltext' link, 2026-12-14.")
add("codex_amiatinus","Codex Amiatinus (oldest complete Latin Vulgate): Library of Congress / World Digital Library copy","versions",1,"open",
    ia("codex-amiatinua"),"Biblioteca Medicea Laurenziana, Amiatino 1",
    "c. 700, the best Vulgate witness.","https://www.loc.gov/item/2021668243/","LoC/WDL: 'unaware of any copyright or other restrictions ... free to use and reuse.' loc.gov blocks automated clients (Cloudflare), so this uses the archive.org copy (3.1 GB PDF, marked public domain).")
add("codex_gigas","Codex Gigas (Stockholm, KB A 148)","versions",3,"open",{"kind":"iiif","manifests":["https://www.manuscripta.se/iiif/100500/manifest.json"]},
    "National Library of Sweden","Largest medieval Latin Bible, with Old Latin Acts and Revelation.","https://manuscripta.se/ms/100500","Images CC BY 4.0.")
add("book_of_kells","Book of Kells","versions",3,"permission_needed",LK("Trinity College Dublin Digital Collections MS 58"),"Trinity College Dublin",
    "Insular Gospel book (c. 800).","https://www.tcd.ie/library/dris/copyright.php","TCD names MS 58 as an exception to its CC BY 4.0 licence: ask Digital.Collections@tcd.ie.")
add("coptic_versions_morgan","Pierpont Morgan Coptic biblical codices (Hamuli)","versions",4,"personal_use",MAN("Morgan Library and Museum (themorgan.org)","https://www.themorgan.org/"),"Morgan Library",
    "Sahidic Coptic Bible books. Only the 20 pages the Morgan site shows (M.569-572), about 450x600 px.","https://www.themorgan.org/terms-and-conditions","Morgan: images 'may be printed or downloaded for personal, educational, or noncommercial use', unaltered, with credit.")
add("augustine_heptateuch_bnf_lat1951","Augustine, Quaestiones in Heptateuchum (BnF Latin 1951): Gallica","fathers",3,"personal_use",
    MAN("Gallica (Bibliotheque nationale de France)","https://gallica.bnf.fr/ark:/12148/btv1b85397203",inbox="img.fathers_manuscripts"),
    "Bibliotheque nationale de France","An early manuscript of Augustine's questions on the first seven books of the Bible. The owner's note says 'binding only': check the 430-page PDF.",
    "https://gallica.bnf.fr/edit/und/conditions-dutilisation-des-contenus-de-gallica","Gallica record: 'Public domain'; non-commercial reuse free with credit 'Source gallica.bnf.fr / BnF'.")
add("rylands_greek_p6","Rylands Greek Papyrus 6 (Manchester), candidate for the creeds item","fathers",4,"personal_use",
    MAN("Manchester Digital Collections","https://www.digitalcollections.manchester.ac.uk/view/MS-GREEK-P-00006/1",inbox="img.creeds_councils_oldest_mss"),
    "University of Manchester Library","Saved by the owner while searching for the oldest creed witnesses; what it contains is still to be confirmed.",
    "https://www.digitalcollections.manchester.ac.uk/","Manchester: download images CC BY-NC 4.0.")
# ---------- early printed Bibles ----------
EP="early_printed_bibles"
add("gutenberg_bible","Gutenberg Bible (Mainz, c. 1455)","early_printed",1,"open",ia("thegutembergbible","LATGUT_DBS_HS"),
    "Various copies (incl. Bavarian State Library via World Digital Library)","The first printed Bible.",IAT,"Public domain (15th c.).","historic_scans/"+EP)
add("complutensian_polyglot","Complutensian Polyglot (Alcala 1514-17, issued 1520-22)","early_printed",1,"open",ia("complutensianpolyglot"),
    "","First printed Greek New Testament and Septuagint, with Hebrew, Aramaic and Latin.",IAT,"Public domain.","historic_scans/"+EP)
add("erasmus_1516","Erasmus, Novum Instrumentum omne (Basel 1516)","early_printed",1,"open",ia("bub_gb_wd8jyWdVYRYC"),
    "Google Books scan","First published Greek New Testament; root of the Textus Receptus.",IAT,"Public domain.","historic_scans/"+EP)
add("erasmus_later_editions","Erasmus NT, later editions (1519, 1522, 1527, 1535)","early_printed",2,"open",
    ias('(title:("novum testamentum omne") OR title:("novum instrumentum")) AND date:[1517 TO 1536]',10),"","How the Textus Receptus changed edition to edition.",IAT,"Public domain.","historic_scans/"+EP)
add("stephanus_1550","Stephanus, Editio Regia Greek NT (Paris 1550) and 1551 (first verse numbers)","early_printed",1,"personal_use",
    {"kind":"iiif","manifests":["https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb11058944/manifest"]},"Bayerische Staatsbibliothek (copy: Regensburg, Staatliche Bibliothek 999/2Script.67)",
    "First critical apparatus; the 1551 edition introduced verse numbers. This BSB copy is the 1550 Gospels-Acts volume; the Epistles volume and 1551 are still to find.",
    "http://mdz-nbn-resolving.de/urn:nbn:de:bvb:12-bsb11058944-4","BSB: 'No copyright - Non-commercial use only' (RightsStatements NoC-NC 1.0). Manifest URL follows the MDZ API pattern; not yet verified.","historic_scans/"+EP)
add("beza_greek_nt","Beza's Greek New Testament (1565-1598)","early_printed",2,"open",
    ias('creator:(beza OR "beze") AND title:(novum testamentum OR "iesu christi") AND date:[1565 TO 1598]',10),"","A main source of the KJV New Testament.",IAT,"Public domain.","historic_scans/"+EP)
add("elzevir_1633","Elzevir Greek NT (1624, 1633: 'Textus Receptus')","early_printed",2,"open",
    ias('date:[1624 TO 1641] AND title:("kaine diatheke" OR "novum testamentum")',10),"","Source of the phrase 'textus receptus'.",IAT,"Public domain.","historic_scans/"+EP)
add("tyndale_nt","Tyndale New Testament (1526, 1534) and facsimiles","early_printed",1,"open",
    ias('creator:(tyndale) AND title:(testament) AND date:[1526 TO 1871]',15),"","First printed English New Testament from Greek.",IAT,"Public domain (incl. 19th-c. facsimiles).","historic_scans/"+EP)
add("luther_bible_1522_1545","Luther Bible: September Testament (1522), full Bible (1534) and 1545","early_printed",1,"open",
    ias('(title:("das newe testament deutzsch") OR title:("biblia das ist die gantze heilige schrifft")) AND date:[1522 TO 1546]',15),"","Luther's German Bible.",IAT,"Public domain.","historic_scans/"+EP)
add("geneva_bible_1560","Geneva Bible (1560)","early_printed",2,"open",
    ias('title:(bible) AND (title:(geneva) OR title:("conteyned in the olde and newe testament")) AND date:[1560 TO 1561]',8),"","The Reformers' English Bible.",IAT,"Public domain.","historic_scans/"+EP)
add("kjv_1611","King James Version, first edition (1611)","early_printed",1,"open",ia("1611-king-james-bible"),
    "","The 1611 'He' Bible.",IAT,"Public domain (1611); scan provenance not stated by uploader.","historic_scans/"+EP)
add("sixtine_clementine_vulgate","Sixtine (1590) and Clementine (1592) Vulgate","early_printed",3,"open",
    ias('title:("biblia sacra vulgatae editionis") AND date:[1590 TO 1600]',8),"","Official Catholic Latin Bible.",IAT,"Public domain.","historic_scans/"+EP)
add("polyglots_antwerp_paris_london","Antwerp (1569-72), Paris (1629-45) and London/Walton (1654-57) Polyglots","early_printed",3,"open",
    ias('title:("biblia sacra polyglotta") OR (title:(hebraice AND chaldaice) AND date:[1568 TO 1660])',25),"","Brought Syriac, Samaritan, Arabic and Ethiopic versions into print.",IAT,"Public domain.","historic_scans/"+EP)
add("tischendorf_octava","Tischendorf, Novum Testamentum Graece, editio octava critica maior (1869-94)","early_printed",3,"open",
    ias('creator:(tischendorf) AND title:("novum testamentum graece") AND date:[1869 TO 1894]',8),"","The great 19th-c. apparatus.",IAT,PDF,"historic_scans/"+EP)
add("westcott_hort_1881","Westcott and Hort, The New Testament in the Original Greek (1881-82)","early_printed",3,"open",
    ias('creator:(westcott) AND title:("new testament in the original greek") AND date:[1881 TO 1896]',6),"","Basis of the modern critical text.",IAT,PDF,"historic_scans/"+EP)
# ---------- church fathers and theologians: page scans of editions ----------
PS="patristic_scans"
add("migne_pg","Migne, Patrologia Graeca (161 vols, 1857-66), complete","fathers",3,"open",ia("PatrologiaGraeca"),
    "J.-P. Migne, Paris","Greek fathers in Greek with Latin translation (about 390 GB).",IAT,"Public domain.","historic_scans/"+PS)
add("migne_pl","Migne, Patrologia Latina (221 vols, 1844-65)","fathers",3,"open",
    ias('title:("patrologiae cursus completus") AND (title:(latina) OR title:("series latina")) AND date:[1840 TO 1905]',300,"identifier asc"),
    "J.-P. Migne, Paris","Latin fathers to Innocent III.",IAT,"Public domain.","historic_scans/"+PS)
add("csel_series","Corpus Scriptorum Ecclesiasticorum Latinorum (Vienna, volumes to 1929)","fathers",3,"open",
    ias('title:("corpus scriptorum ecclesiasticorum latinorum") AND date:[1866 TO 1929]',120,["sanctiaureliaugu281augu","sanctiaureliaugu401augu","sanctiaureliaugu402augu","sanctiaureliaugu42augu","corpusscriptorum60auguuoft"]),
    "Vienna Academy","Critical Latin patristic editions.",IAT,PDF+" Skips the CSEL volumes the church-fathers job already has.","historic_scans/"+PS)
add("gcs_series","Die griechischen christlichen Schriftsteller (Berlin, volumes to 1929)","fathers",3,"open",
    ias('title:("griechischen christlichen schriftsteller") AND date:[1897 TO 1929]',80,["origeneswerke05orig"]),
    "Berlin Academy","Critical Greek patristic editions.",IAT,PDF,"historic_scans/"+PS)
add("maurist_augustine","Augustine, Maurist edition of the Opera (Paris 1679-1700)","fathers",2,"open",
    ias('title:("augustini") AND title:(opera OR operum) AND date:[1679 TO 1700]',20),"Benedictines of St Maur","Standard edition of Augustine for 200 years.",IAT,"Public domain.","historic_scans/"+PS)
add("erasmus_fathers_editions","Erasmus' Froben edition of Augustine's works (Basel 1528-29)","fathers",3,"open",
    ias('title:(augustini) AND (title:operum OR title:tomus) AND date:[1528 TO 1530]',20),"Froben, Basel","Renaissance editions that shaped the Reformation's reading of the fathers.",IAT,"Public domain.","historic_scans/"+PS)
add("fathers_manuscripts","Early manuscripts of the fathers' works (Augustine, Jerome, Gregory, Athanasius...)","fathers",3,"personal_use",
    LK("Weekly research pass: find the oldest MSS of Augustine, Jerome and Gregory the Great on e-codices, Gallica, the British Library and MDZ (BSB) with open/NC terms, and add IIIF entries"),
    "Various","Photos of the oldest copies of the fathers' writings.","","Per-library terms; added one by one.")
add("creeds_councils_oldest_mss","Oldest manuscripts of the Nicene Creed and the Chalcedon Definition (conciliar collections)","fathers",2,"personal_use",
    LK("Find the oldest Greek and Latin conciliar collections holding the Nicene Creed and the Chalcedonian Definition on DigiVatLib (permission), Gallica and MDZ (BSB) and add IIIF entries per shelfmark"),
    "Vatican Library, BnF, Bayerische Staatsbibliothek","The earliest written witnesses to the creeds' wording.","",
    "Gallica: non-commercial reuse free; BSB: mostly NoC-NC; Vatican: permission needed. Requested by the trustworthiness-archive thread (2026-12-14).")
add("reformation_confessions_first_prints","First prints of the Augsburg Confession (1531), Heidelberg Catechism (1563) and Canons of Dort (1619-20)","theologians",2,"open",
    ia("bub_gb_AP47AAAAcAAJ","11290353bsb","11301719bsb","ned-kbn-all-00001448-001","ned-kbn-all-00001297-001"),
    "BSB, KB (National Library of the Netherlands), Google Books","Confessional texts of the Lutheran and Reformed churches in their first printings.",IAT,
    "Public domain (16th-17th c.). Augsburg: 1531 German editio princeps; Dort: 1619 Dutch 'Oordeel' and the 1620 Latin Acta with the Canons.","historic_scans/theologian_scans")
TS="theologian_scans"
add("aquinas_leonine","Thomas Aquinas, Leonine edition (Rome, volumes 1882-1930)","theologians",3,"open",
    ias('title:("iussu impensaque leonis xiii") AND date:[1882 TO 1930]',30),"Leonine Commission","Critical edition of Aquinas, incl. the Summa Theologiae.",IAT,PDF,"historic_scans/"+TS)
add("luther_weimar","Luther, Weimar Ausgabe (volumes 1883-1929)","theologians",3,"open",
    ias('title:("luthers werke") AND title:(kritische OR gesamtausgabe) AND date:[1883 TO 1929]',150),"Weimar","Critical edition of Luther's works.",IAT,PDF,"historic_scans/"+TS)
add("luther_95_theses_prints","Luther's 95 Theses and 1520 treatises: original prints","theologians",2,"open",
    ias('creator:(luther) AND date:[1517 TO 1521]',40),"","Founding Reformation documents in their first printings.",IAT,"Public domain.","historic_scans/"+TS)
add("calvin_opera","Calvin, Ioannis Calvini Opera quae supersunt omnia (Corpus Reformatorum, 1863-1900)","theologians",3,"open",
    ias('title:("calvini opera quae supersunt omnia")',70),"Brunswick","Critical edition of Calvin's works.",IAT,PDF,"historic_scans/"+TS)
add("calvin_institutes_editions","Calvin, Institutio Christianae Religionis: 1536, 1539 and 1559 editions","theologians",2,"open",
    ias('creator:(calvin) AND title:(institutio) AND date:[1536 TO 1560]',15),"","First editions of the Institutes.",IAT,"Public domain.","historic_scans/"+TS)
add("anselm_bernard_bonaventure","Anselm, Bernard and Bonaventure: standard Opera (Gerberon 1675, Mabillon 1690, Quaracchi 1882-1902)","theologians",4,"open",
    ias('title:("opera omnia") AND (title:bonaventurae OR title:anselmi OR title:bernardi) AND date:[1675 TO 1929]',40),"","Medieval theology.",IAT,PDF,"historic_scans/"+TS)
add("wesley_works_jackson","John Wesley, Works (Jackson edition, 1829-31 / 1872)","theologians",4,"open",
    ias('creator:(wesley) AND title:("works of the rev. john wesley") AND date:[1829 TO 1872]',16),"","Wesley's sermons, journals and letters.",IAT,PDF,"historic_scans/"+TS)
add("edwards_works_19c","Jonathan Edwards, Works (Worcester 1808-09; Dwight 1829-30)","theologians",4,"open",
    ias('creator:(edwards) AND title:("works of president edwards" OR "works of jonathan edwards") AND date:[1808 TO 1850]',15),"","American Reformed theology.",IAT,PDF,"historic_scans/"+TS)

# ---------- searchable tags (prefix:value). Explicit facts first, then rules by group and title ----------
T={ # id: (date, languages, corpus, witness sigla)
 "sinaiticus_bl_iiif":("4th-century","greek","septuagint;new-testament","01;aleph;Rahlfs-S"),
 "sinaiticus_lake_nt_1911":("4th-century","greek","new-testament","01;aleph"),
 "sinaiticus_lake_ot_1922":("4th-century","greek","septuagint","Rahlfs-S"),
 "sinaiticus_tischendorf_1862":("4th-century","greek","septuagint;new-testament","01;aleph"),
 "sinaiticus_online":("4th-century","greek","septuagint;new-testament","01;aleph"),
 "alexandrinus_bm_1909":("5th-century","greek","septuagint;new-testament","02;A"),
 "alexandrinus_thompson_1879":("5th-century","greek","septuagint;new-testament","02;A"),
 "vaticanus_phototypic":("4th-century","greek","septuagint;new-testament","03;B"),
 "vaticanus_digivatlib":("4th-century","greek","septuagint;new-testament","03;B"),
 "p75_hanna_vatican":("3rd-century","greek","new-testament","P75"),
 "bezae_1899":("5th-century","greek;latin","new-testament","05;D"),
 "bezae_cudl":("5th-century","greek;latin","new-testament","05;D"),
 "washington_facsimiles":("5th-century","greek","new-testament;septuagint","032;W"),
 "washington_smithsonian":("5th-century","greek","new-testament","032;W"),
 "ephraemi_gallica":("5th-century","greek","septuagint;new-testament","04;C"),
 "claromontanus_gallica":("6th-century","greek;latin","new-testament","06;Dp"),
 "sangallensis_delta":("9th-century","greek;latin","new-testament","037;Delta"),
 "chester_beatty_papyri_cbl":("3rd-century","greek","new-testament;septuagint","P45;P46;P47"),
 "chester_beatty_kenyon_1933":("3rd-century","greek","new-testament;septuagint","P45;P46;P47"),
 "michigan_p46":("3rd-century","greek","new-testament","P46"),
 "bodmer_p66":("3rd-century","greek","new-testament","P66"),
 "bodmer_p72_jude":("4th-century","greek","new-testament","P72"),
 "p52_rylands":("2nd-century","greek","new-testament","P52"),
 "marchalianus_vatican":("6th-century","greek","septuagint","Rahlfs-Q"),
 "leningrad_codex":("11th-century","hebrew","hebrew-bible","B19a;L"),
 "leningrad_codex_wsrp":("11th-century","hebrew","hebrew-bible","B19a;L"),
 "aleppo_codex":("10th-century","hebrew","hebrew-bible","A;Aleppo"),
 "london_codex_or4445":("10th-century","hebrew","hebrew-bible","Or4445"),
 "openn_bl_hebrew":("10th-15th-century","hebrew","hebrew-bible",""),
 "cairo_codex_prophets":("10th-century","hebrew","hebrew-bible","C;Cairensis"),
 "dss_leon_levy":("3rd-century-BC-1st-century","hebrew;aramaic;greek","hebrew-bible;dead-sea-scrolls",""),
 "dss_israel_museum":("2nd-century-BC","hebrew","hebrew-bible;dead-sea-scrolls","1QIsa-a"),
 "nash_papyrus_cudl":("2nd-century-BC","hebrew","hebrew-bible","Nash"),
 "cairo_genizah_biblical":("9th-12th-century","hebrew","hebrew-bible",""),
 "biblia_rabbinica_1524":("16th-century","hebrew;aramaic","hebrew-bible","Bomberg"),
 "peshitta_ambrosianus":("6th-7th-century","syriac","peshitta;old-testament","7a1"),
 "sangallensis_1395_vulgate":("5th-century","latin","vulgate;gospels",""),
 "codex_argenteus_1927":("6th-century","gothic","new-testament",""),
 "codex_argenteus_uppsala":("6th-century","gothic","new-testament",""),
 "codex_amiatinus":("8th-century","latin","vulgate","A;Amiatinus"),
 "codex_gigas":("13th-century","latin","vulgate;old-latin",""),
 "book_of_kells":("9th-century","latin","vulgate;gospels",""),
 "gutenberg_bible":("15th-century","latin","vulgate",""),
 "complutensian_polyglot":("16th-century","hebrew;greek;latin;aramaic","polyglot",""),
 "erasmus_1516":("16th-century","greek;latin","new-testament;textus-receptus",""),
 "erasmus_later_editions":("16th-century","greek;latin","new-testament;textus-receptus",""),
 "stephanus_1550":("16th-century","greek","new-testament;textus-receptus",""),
 "beza_greek_nt":("16th-century","greek;latin","new-testament;textus-receptus",""),
 "elzevir_1633":("17th-century","greek","new-testament;textus-receptus",""),
 "tyndale_nt":("16th-century","english","new-testament;english-bible",""),
 "luther_bible_1522_1545":("16th-century","german","german-bible",""),
 "geneva_bible_1560":("16th-century","english","english-bible",""),
 "kjv_1611":("17th-century","english","english-bible",""),
 "migne_pg":("19th-century-edition","greek;latin","patristics",""),
 "migne_pl":("19th-century-edition","latin","patristics",""),
 "reformation_confessions_first_prints":("16th-17th-century","german;latin;dutch","confessions;creeds",""),
 "creeds_councils_oldest_mss":("","greek;latin","creeds;councils",""),
}
TYPE={"greek_bible":"manuscript","hebrew_bible":"manuscript","versions":"manuscript","early_printed":"early-print","fathers":"edition-scan","theologians":"edition-scan"}
def tags_for(i):
    t=[f"group:{i['group']}",f"rights:{i['rights_class']}",f"priority:{i['priority']}"]
    title=i['title'].lower()
    typ=TYPE[i['group']]
    if i['fetch']['kind']=="manual" or i['nas_subdir'].startswith("manuscript_images/fathers"): typ="manuscript" if typ=="edition-scan" else typ
    if "facsimile" in title: typ="photo-facsimile"
    elif typ=="manuscript": typ="manuscript-photos"
    if i['group'] in ("fathers","theologians") and any(w in title for w in ("first print","original print","1536","1520","1528","manuscripts")): typ="early-print" if "manuscripts" not in title else "manuscript-photos"
    t.append(f"type:{typ}")
    date,langs,corpus,sig=T.get(i['id'],("","","",""))
    if date: t.append(f"date:{date}")
    t+= [f"lang:{x}" for x in langs.split(";") if x]
    t+= [f"corpus:{x}" for x in corpus.split(";") if x]
    t+= [f"witness:{x}" for x in sig.split(";") if x]
    if i['group'] in ("fathers",) and "corpus:patristics" not in t: t.append("corpus:patristics")
    if i['group']=="theologians": t.append("corpus:theology")
    t.append("topic:"+("text-transmission" if i['group'] in ("greek_bible","hebrew_bible","versions","early_printed") else "doctrine-history"))
    if i.get('holder'): t.append("holder:"+i['holder'].split(",")[0].split("(")[0].strip())
    return t
for i in I: i["tags"]=tags_for(i)
cat={"schema":"logos_image_crawl_catalog.v1","task_id":"T816","updated":"2026-12-10",
 "note":"Rights classes are AI drafts from each holder's published terms, for the owner's personal, non-commercial study only. Only the owner decides rights for any other use.",
 "items":I}
json.dump(cat,open(__import__("pathlib").Path(__file__).with_name("catalog.json"),"w",encoding="utf-8"),indent=1,ensure_ascii=False)
from collections import Counter
print(len(I),Counter(i["rights_class"] for i in I),Counter(i["fetch"]["kind"] for i in I))
