import os
import sqlite3
from datetime import datetime
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, flash, session, g, abort

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'kitapnerede.db')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'gif'}

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'kitapnerede-gelistirme-anahtari-degistir')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024

for folder in ['books', 'profiles', 'ads']:
    os.makedirs(os.path.join(UPLOAD_FOLDER, folder), exist_ok=True)

CATEGORIES = ['Roman', 'Kişisel Gelişim', 'Tarih', 'Çocuk', 'Akademik', 'Sınav Hazırlık', 'Felsefe', 'Bilim', 'Sanat', 'Çizgi Roman', 'Ekonomi', 'Şiir', 'Edebiyat', 'Ders Kitabı', 'Yabancı Dil', 'Diğer']
CONDITIONS = ['Sıfır gibi', 'İyi', 'Orta', 'Yıpranmış']
CITIES = ['Adana','Adıyaman','Afyonkarahisar','Ağrı','Amasya','Ankara','Antalya','Artvin','Aydın','Balıkesir','Bilecik','Bingöl','Bitlis','Bolu','Burdur','Bursa','Çanakkale','Çankırı','Çorum','Denizli','Diyarbakır','Edirne','Elazığ','Erzincan','Erzurum','Eskişehir','Gaziantep','Giresun','Gümüşhane','Hakkari','Hatay','Isparta','Mersin','İstanbul','İzmir','Kars','Kastamonu','Kayseri','Kırklareli','Kırşehir','Kocaeli','Konya','Kütahya','Malatya','Manisa','Kahramanmaraş','Mardin','Muğla','Muş','Nevşehir','Niğde','Ordu','Rize','Sakarya','Samsun','Siirt','Sinop','Sivas','Tekirdağ','Tokat','Trabzon','Tunceli','Şanlıurfa','Uşak','Van','Yozgat','Zonguldak','Aksaray','Bayburt','Karaman','Kırıkkale','Batman','Şırnak','Bartın','Ardahan','Iğdır','Yalova','Karabük','Kilis','Osmaniye','Düzce']
DISTRICTS = {
 'İstanbul':['Adalar','Arnavutköy','Ataşehir','Avcılar','Bağcılar','Bahçelievler','Bakırköy','Başakşehir','Bayrampaşa','Beşiktaş','Beykoz','Beylikdüzü','Beyoğlu','Büyükçekmece','Çatalca','Çekmeköy','Esenler','Esenyurt','Eyüpsultan','Fatih','Gaziosmanpaşa','Güngören','Kadıköy','Kağıthane','Kartal','Küçükçekmece','Maltepe','Pendik','Sancaktepe','Sarıyer','Silivri','Sultanbeyli','Sultangazi','Şile','Şişli','Tuzla','Ümraniye','Üsküdar','Zeytinburnu'],
 'Ankara':['Altındağ','Ayaş','Bala','Beypazarı','Çamlıdere','Çankaya','Çubuk','Elmadağ','Gölbaşı','Güdül','Haymana','Kalecik','Kızılcahamam','Nallıhan','Polatlı','Pursaklar','Sincan','Şereflikoçhisar','Yenimahalle','Keçiören','Mamak','Kazan','Akyurt','Etimesgut'],
 'İzmir':['Aliağa','Balçova','Bayındır','Bayraklı','Bergama','Bornova','Buca','Çeşme','Çiğli','Dikili','Foça','Gaziemir','Güzelbahçe','Karabağlar','Karaburun','Karşıyaka','Kemalpaşa','Kınık','Kiraz','Konak','Menderes','Menemen','Narlıdere','Ödemiş','Seferihisar','Selçuk','Tire','Torbalı','Urla'],
 'Samsun':['19 Mayıs','Alaçam','Asarcık','Atakum','Ayvacık','Bafra','Canik','Çarşamba','Havza','İlkadım','Kavak','Ladik','Salıpazarı','Tekkeköy','Terme','Vezirköprü','Yakakent'],
 'Bursa':['Büyükorhan','Gemlik','Gürsu','Harmancık','İnegöl','İznik','Karacabey','Keles','Kestel','Mudanya','Mustafakemalpaşa','Nilüfer','Orhaneli','Orhangazi','Osmangazi','Yenişehir','Yıldırım'],
 'Antalya':['Akseki','Aksu','Alanya','Demre','Döşemealtı','Elmalı','Finike','Gazipaşa','Gündoğmuş','İbradı','Kaş','Kemer','Kepez','Konyaaltı','Korkuteli','Kumluca','Manavgat','Muratpaşa','Serik'],
 'Adana':['Aladağ','Ceyhan','Çukurova','Feke','İmamoğlu','Karaisalı','Karataş','Kozan','Pozantı','Saimbeyli','Sarıçam','Seyhan','Tufanbeyli','Yumurtalık','Yüreğir'],
 'Konya':['Ahırlı','Akören','Akşehir','Altınekin','Beyşehir','Bozkır','Cihanbeyli','Çeltik','Çumra','Derbent','Derebucak','Doğanhisar','Emirgazi','Ereğli','Güneysınır','Hadim','Halkapınar','Hüyük','Ilgın','Kadınhanı','Karapınar','Karatay','Kulu','Meram','Sarayönü','Selçuklu','Seydişehir','Taşkent','Tuzlukçu','Yalıhüyük','Yunak'],
 'Kocaeli':['Başiskele','Çayırova','Darıca','Derince','Dilovası','Gebze','Gölcük','İzmit','Kandıra','Karamürsel','Kartepe','Körfez'],
 'Trabzon':['Akçaabat','Araklı','Arsin','Beşikdüzü','Çarşıbaşı','Çaykara','Dernekpazarı','Düzköy','Hayrat','Köprübaşı','Maçka','Of','Ortahisar','Sürmene','Şalpazarı','Tonya','Vakfıkebir','Yomra'],
 'Diyarbakır':['Bağlar','Bismil','Çermik','Çınar','Çüngüş','Dicle','Eğil','Ergani','Hani','Hazro','Kayapınar','Kocaköy','Kulp','Lice','Silvan','Sur','Yenişehir']
}
for c in CITIES:
    DISTRICTS.setdefault(c, ['Merkez'])

# 81 ilin ilçe listesi: arama, kitap ekleme, kayıt ve profil ayarlarında kullanılır.
DISTRICTS.update({
 'Adana':['Aladağ','Ceyhan','Çukurova','Feke','İmamoğlu','Karaisalı','Karataş','Kozan','Pozantı','Saimbeyli','Sarıçam','Seyhan','Tufanbeyli','Yumurtalık','Yüreğir'],
 'Adıyaman':['Besni','Çelikhan','Gerger','Gölbaşı','Kahta','Merkez','Samsat','Sincik','Tut'],
 'Afyonkarahisar':['Başmakçı','Bayat','Bolvadin','Çay','Çobanlar','Dazkırı','Dinar','Emirdağ','Evciler','Hocalar','İhsaniye','İscehisar','Kızılören','Merkez','Sandıklı','Sinanpaşa','Sultandağı','Şuhut'],
 'Ağrı':['Diyadin','Doğubayazıt','Eleşkirt','Hamur','Merkez','Patnos','Taşlıçay','Tutak'],
 'Amasya':['Göynücek','Gümüşhacıköy','Hamamözü','Merkez','Merzifon','Suluova','Taşova'],
 'Ankara':['Akyurt','Altındağ','Ayaş','Bala','Beypazarı','Çamlıdere','Çankaya','Çubuk','Elmadağ','Etimesgut','Evren','Gölbaşı','Güdül','Haymana','Kahramankazan','Kalecik','Keçiören','Kızılcahamam','Mamak','Nallıhan','Polatlı','Pursaklar','Sincan','Şereflikoçhisar','Yenimahalle'],
 'Antalya':['Akseki','Aksu','Alanya','Demre','Döşemealtı','Elmalı','Finike','Gazipaşa','Gündoğmuş','İbradı','Kaş','Kemer','Kepez','Konyaaltı','Korkuteli','Kumluca','Manavgat','Muratpaşa','Serik'],
 'Artvin':['Ardanuç','Arhavi','Borçka','Hopa','Kemalpaşa','Merkez','Murgul','Şavşat','Yusufeli'],
 'Aydın':['Bozdoğan','Buharkent','Çine','Didim','Efeler','Germencik','İncirliova','Karacasu','Karpuzlu','Koçarlı','Köşk','Kuşadası','Kuyucak','Nazilli','Söke','Sultanhisar','Yenipazar'],
 'Balıkesir':['Altıeylül','Ayvalık','Balya','Bandırma','Bigadiç','Burhaniye','Dursunbey','Edremit','Erdek','Gömeç','Gönen','Havran','İvrindi','Karesi','Kepsut','Manyas','Marmara','Savaştepe','Sındırgı','Susurluk'],
 'Bilecik':['Bozüyük','Gölpazarı','İnhisar','Merkez','Osmaneli','Pazaryeri','Söğüt','Yenipazar'],
 'Bingöl':['Adaklı','Genç','Karlıova','Kiğı','Merkez','Solhan','Yayladere','Yedisu'],
 'Bitlis':['Adilcevaz','Ahlat','Güroymak','Hizan','Merkez','Mutki','Tatvan'],
 'Bolu':['Dörtdivan','Gerede','Göynük','Kıbrıscık','Mengen','Merkez','Mudurnu','Seben','Yeniçağa'],
 'Burdur':['Ağlasun','Altınyayla','Bucak','Çavdır','Çeltikçi','Gölhisar','Karamanlı','Kemer','Merkez','Tefenni','Yeşilova'],
 'Bursa':['Büyükorhan','Gemlik','Gürsu','Harmancık','İnegöl','İznik','Karacabey','Keles','Kestel','Mudanya','Mustafakemalpaşa','Nilüfer','Orhaneli','Orhangazi','Osmangazi','Yenişehir','Yıldırım'],
 'Çanakkale':['Ayvacık','Bayramiç','Biga','Bozcaada','Çan','Eceabat','Ezine','Gelibolu','Gökçeada','Lapseki','Merkez','Yenice'],
 'Çankırı':['Atkaracalar','Bayramören','Çerkeş','Eldivan','Ilgaz','Kızılırmak','Korgun','Kurşunlu','Merkez','Orta','Şabanözü','Yapraklı'],
 'Çorum':['Alaca','Bayat','Boğazkale','Dodurga','İskilip','Kargı','Laçin','Mecitözü','Merkez','Oğuzlar','Ortaköy','Osmancık','Sungurlu','Uğurludağ'],
 'Denizli':['Acıpayam','Babadağ','Baklan','Bekilli','Beyağaç','Bozkurt','Buldan','Çal','Çameli','Çardak','Çivril','Güney','Honaz','Kale','Merkezefendi','Pamukkale','Sarayköy','Serinhisar','Tavas'],
 'Diyarbakır':['Bağlar','Bismil','Çermik','Çınar','Çüngüş','Dicle','Eğil','Ergani','Hani','Hazro','Kayapınar','Kocaköy','Kulp','Lice','Silvan','Sur','Yenişehir'],
 'Edirne':['Enez','Havsa','İpsala','Keşan','Lalapaşa','Meriç','Merkez','Süloğlu','Uzunköprü'],
 'Elazığ':['Ağın','Alacakaya','Arıcak','Baskil','Karakoçan','Keban','Kovancılar','Maden','Merkez','Palu','Sivrice'],
 'Erzincan':['Çayırlı','İliç','Kemah','Kemaliye','Merkez','Otlukbeli','Refahiye','Tercan','Üzümlü'],
 'Erzurum':['Aşkale','Aziziye','Çat','Hınıs','Horasan','İspir','Karaçoban','Karayazı','Köprüköy','Narman','Oltu','Olur','Palandöken','Pasinler','Pazaryolu','Şenkaya','Tekman','Tortum','Uzundere','Yakutiye'],
 'Eskişehir':['Alpu','Beylikova','Çifteler','Günyüzü','Han','İnönü','Mahmudiye','Mihalgazi','Mihalıççık','Odunpazarı','Sarıcakaya','Seyitgazi','Sivrihisar','Tepebaşı'],
 'Gaziantep':['Araban','İslahiye','Karkamış','Nizip','Nurdağı','Oğuzeli','Şahinbey','Şehitkamil','Yavuzeli'],
 'Giresun':['Alucra','Bulancak','Çamoluk','Çanakçı','Dereli','Doğankent','Espiye','Eynesil','Görele','Güce','Keşap','Merkez','Piraziz','Şebinkarahisar','Tirebolu','Yağlıdere'],
 'Gümüşhane':['Kelkit','Köse','Kürtün','Merkez','Şiran','Torul'],
 'Hakkari':['Çukurca','Derecik','Merkez','Şemdinli','Yüksekova'],
 'Hatay':['Altınözü','Antakya','Arsuz','Belen','Defne','Dörtyol','Erzin','Hassa','İskenderun','Kırıkhan','Kumlu','Payas','Reyhanlı','Samandağ','Yayladağı'],
 'Isparta':['Aksu','Atabey','Eğirdir','Gelendost','Gönen','Keçiborlu','Merkez','Senirkent','Sütçüler','Şarkikaraağaç','Uluborlu','Yalvaç','Yenişarbademli'],
 'Mersin':['Akdeniz','Anamur','Aydıncık','Bozyazı','Çamlıyayla','Erdemli','Gülnar','Mezitli','Mut','Silifke','Tarsus','Toroslar','Yenişehir'],
 'İstanbul':['Adalar','Arnavutköy','Ataşehir','Avcılar','Bağcılar','Bahçelievler','Bakırköy','Başakşehir','Bayrampaşa','Beşiktaş','Beykoz','Beylikdüzü','Beyoğlu','Büyükçekmece','Çatalca','Çekmeköy','Esenler','Esenyurt','Eyüpsultan','Fatih','Gaziosmanpaşa','Güngören','Kadıköy','Kağıthane','Kartal','Küçükçekmece','Maltepe','Pendik','Sancaktepe','Sarıyer','Silivri','Sultanbeyli','Sultangazi','Şile','Şişli','Tuzla','Ümraniye','Üsküdar','Zeytinburnu'],
 'İzmir':['Aliağa','Balçova','Bayındır','Bayraklı','Bergama','Beydağ','Bornova','Buca','Çeşme','Çiğli','Dikili','Foça','Gaziemir','Güzelbahçe','Karabağlar','Karaburun','Karşıyaka','Kemalpaşa','Kınık','Kiraz','Konak','Menderes','Menemen','Narlıdere','Ödemiş','Seferihisar','Selçuk','Tire','Torbalı','Urla'],
 'Kars':['Akyaka','Arpaçay','Digor','Kağızman','Merkez','Sarıkamış','Selim','Susuz'],
 'Kastamonu':['Abana','Ağlı','Araç','Azdavay','Bozkurt','Cide','Çatalzeytin','Daday','Devrekani','Doğanyurt','Hanönü','İhsangazi','İnebolu','Küre','Merkez','Pınarbaşı','Seydiler','Şenpazar','Taşköprü','Tosya'],
 'Kayseri':['Akkışla','Bünyan','Develi','Felahiye','Hacılar','İncesu','Kocasinan','Melikgazi','Özvatan','Pınarbaşı','Sarıoğlan','Sarız','Talas','Tomarza','Yahyalı','Yeşilhisar'],
 'Kırklareli':['Babaeski','Demirköy','Kofçaz','Lüleburgaz','Merkez','Pehlivanköy','Pınarhisar','Vize'],
 'Kırşehir':['Akçakent','Akpınar','Boztepe','Çiçekdağı','Kaman','Merkez','Mucur'],
 'Kocaeli':['Başiskele','Çayırova','Darıca','Derince','Dilovası','Gebze','Gölcük','İzmit','Kandıra','Karamürsel','Kartepe','Körfez'],
 'Konya':['Ahırlı','Akören','Akşehir','Altınekin','Beyşehir','Bozkır','Cihanbeyli','Çeltik','Çumra','Derbent','Derebucak','Doğanhisar','Emirgazi','Ereğli','Güneysınır','Hadim','Halkapınar','Hüyük','Ilgın','Kadınhanı','Karapınar','Karatay','Kulu','Meram','Sarayönü','Selçuklu','Seydişehir','Taşkent','Tuzlukçu','Yalıhüyük','Yunak'],
 'Kütahya':['Altıntaş','Aslanapa','Çavdarhisar','Domaniç','Dumlupınar','Emet','Gediz','Hisarcık','Merkez','Pazarlar','Simav','Şaphane','Tavşanlı'],
 'Malatya':['Akçadağ','Arapgir','Arguvan','Battalgazi','Darende','Doğanşehir','Doğanyol','Hekimhan','Kale','Kuluncak','Pütürge','Yazıhan','Yeşilyurt'],
 'Manisa':['Ahmetli','Akhisar','Alaşehir','Demirci','Gölmarmara','Gördes','Kırkağaç','Köprübaşı','Kula','Salihli','Sarıgöl','Saruhanlı','Selendi','Soma','Şehzadeler','Turgutlu','Yunusemre'],
 'Kahramanmaraş':['Afşin','Andırın','Çağlayancerit','Dulkadiroğlu','Ekinözü','Elbistan','Göksun','Nurhak','Onikişubat','Pazarcık','Türkoğlu'],
 'Mardin':['Artuklu','Dargeçit','Derik','Kızıltepe','Mazıdağı','Midyat','Nusaybin','Ömerli','Savur','Yeşilli'],
 'Muğla':['Bodrum','Dalaman','Datça','Fethiye','Kavaklıdere','Köyceğiz','Marmaris','Menteşe','Milas','Ortaca','Seydikemer','Ula','Yatağan'],
 'Muş':['Bulanık','Hasköy','Korkut','Malazgirt','Merkez','Varto'],
 'Nevşehir':['Acıgöl','Avanos','Derinkuyu','Gülşehir','Hacıbektaş','Kozaklı','Merkez','Ürgüp'],
 'Niğde':['Altunhisar','Bor','Çamardı','Çiftlik','Merkez','Ulukışla'],
 'Ordu':['Akkuş','Altınordu','Aybastı','Çamaş','Çatalpınar','Çaybaşı','Fatsa','Gölköy','Gülyalı','Gürgentepe','İkizce','Kabadüz','Kabataş','Korgan','Kumru','Mesudiye','Perşembe','Ulubey','Ünye'],
 'Rize':['Ardeşen','Çamlıhemşin','Çayeli','Derepazarı','Fındıklı','Güneysu','Hemşin','İkizdere','İyidere','Kalkandere','Merkez','Pazar'],
 'Sakarya':['Adapazarı','Akyazı','Arifiye','Erenler','Ferizli','Geyve','Hendek','Karapürçek','Karasu','Kaynarca','Kocaali','Pamukova','Sapanca','Serdivan','Söğütlü','Taraklı'],
 'Samsun':['19 Mayıs','Alaçam','Asarcık','Atakum','Ayvacık','Bafra','Canik','Çarşamba','Havza','İlkadım','Kavak','Ladik','Salıpazarı','Tekkeköy','Terme','Vezirköprü','Yakakent'],
 'Siirt':['Baykan','Eruh','Kurtalan','Merkez','Pervari','Şirvan','Tillo'],
 'Sinop':['Ayancık','Boyabat','Dikmen','Durağan','Erfelek','Gerze','Merkez','Saraydüzü','Türkeli'],
 'Sivas':['Akıncılar','Altınyayla','Divriği','Doğanşar','Gemerek','Gölova','Gürün','Hafik','İmranlı','Kangal','Koyulhisar','Merkez','Suşehri','Şarkışla','Ulaş','Yıldızeli','Zara'],
 'Tekirdağ':['Çerkezköy','Çorlu','Ergene','Hayrabolu','Kapaklı','Malkara','Marmaraereğlisi','Muratlı','Saray','Süleymanpaşa','Şarköy'],
 'Tokat':['Almus','Artova','Başçiftlik','Erbaa','Merkez','Niksar','Pazar','Reşadiye','Sulusaray','Turhal','Yeşilyurt','Zile'],
 'Trabzon':['Akçaabat','Araklı','Arsin','Beşikdüzü','Çarşıbaşı','Çaykara','Dernekpazarı','Düzköy','Hayrat','Köprübaşı','Maçka','Of','Ortahisar','Sürmene','Şalpazarı','Tonya','Vakfıkebir','Yomra'],
 'Tunceli':['Çemişgezek','Hozat','Mazgirt','Merkez','Nazımiye','Ovacık','Pertek','Pülümür'],
 'Şanlıurfa':['Akçakale','Birecik','Bozova','Ceylanpınar','Eyyübiye','Halfeti','Haliliye','Harran','Hilvan','Karaköprü','Siverek','Suruç','Viranşehir'],
 'Uşak':['Banaz','Eşme','Karahallı','Merkez','Sivaslı','Ulubey'],
 'Van':['Bahçesaray','Başkale','Çaldıran','Çatak','Edremit','Erciş','Gevaş','Gürpınar','İpekyolu','Muradiye','Özalp','Saray','Tuşba'],
 'Yozgat':['Akdağmadeni','Aydıncık','Boğazlıyan','Çandır','Çayıralan','Çekerek','Kadışehri','Merkez','Saraykent','Sarıkaya','Sorgun','Şefaatli','Yenifakılı','Yerköy'],
 'Zonguldak':['Alaplı','Çaycuma','Devrek','Ereğli','Gökçebey','Kilimli','Kozlu','Merkez'],
 'Aksaray':['Ağaçören','Eskil','Gülağaç','Güzelyurt','Merkez','Ortaköy','Sarıyahşi','Sultanhanı'],
 'Bayburt':['Aydıntepe','Demirözü','Merkez'],
 'Karaman':['Ayrancı','Başyayla','Ermenek','Kazımkarabekir','Merkez','Sarıveliler'],
 'Kırıkkale':['Bahşılı','Balışeyh','Çelebi','Delice','Karakeçili','Keskin','Merkez','Sulakyurt','Yahşihan'],
 'Batman':['Beşiri','Gercüş','Hasankeyf','Kozluk','Merkez','Sason'],
 'Şırnak':['Beytüşşebap','Cizre','Güçlükonak','İdil','Merkez','Silopi','Uludere'],
 'Bartın':['Amasra','Kurucaşile','Merkez','Ulus'],
 'Ardahan':['Çıldır','Damal','Göle','Hanak','Merkez','Posof'],
 'Iğdır':['Aralık','Karakoyunlu','Merkez','Tuzluca'],
 'Yalova':['Altınova','Armutlu','Çınarcık','Çiftlikköy','Merkez','Termal'],
 'Karabük':['Eflani','Eskipazar','Merkez','Ovacık','Safranbolu','Yenice'],
 'Kilis':['Elbeyli','Merkez','Musabeyli','Polateli'],
 'Osmaniye':['Bahçe','Düziçi','Hasanbeyli','Kadirli','Merkez','Sumbas','Toprakkale'],
 'Düzce':['Akçakoca','Cumayeri','Çilimli','Gölyaka','Gümüşova','Kaynaşlı','Merkez','Yığılca']
})



def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file, folder):
    if not file or file.filename == '' or not allowed_file(file.filename):
        return None
    filename = secure_filename(file.filename)
    name, ext = os.path.splitext(filename)
    final_name = f"{name}_{int(datetime.utcnow().timestamp())}{ext.lower()}"
    path = os.path.join(app.config['UPLOAD_FOLDER'], folder, final_name)
    file.save(path)
    return f"uploads/{folder}/{final_name}"


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def query_one(sql, params=()):
    return get_db().execute(sql, params).fetchone()

def query_all(sql, params=()):
    return get_db().execute(sql, params).fetchall()

def execute(sql, params=()):
    db = get_db()
    cur = db.execute(sql, params)
    db.commit()
    return cur


def ensure_column(db, table, column, definition):
    cols = [r[1] for r in db.execute(f"PRAGMA table_info({table})").fetchall()]
    if column not in cols:
        db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        city TEXT,
        district TEXT,
        bio TEXT,
        avatar TEXT,
        role TEXT DEFAULT 'user',
        is_active INTEGER DEFAULT 1,
        last_seen TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        author TEXT,
        category TEXT,
        city TEXT,
        district TEXT,
        price REAL DEFAULT 0,
        donation INTEGER DEFAULT 0,
        book_condition TEXT,
        description TEXT,
        image TEXT,
        status TEXT DEFAULT 'active',
        view_count INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS favorites (user_id INTEGER NOT NULL, book_id INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(user_id, book_id));
    CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, sender_id INTEGER NOT NULL, receiver_id INTEGER NOT NULL, book_id INTEGER, body TEXT NOT NULL, is_read INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS ads (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT, image TEXT, url TEXT, placement TEXT DEFAULT 'orta_banner', duration INTEGER DEFAULT 5, sort_order INTEGER DEFAULT 0, is_active INTEGER DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS book_reports (id INTEGER PRIMARY KEY AUTOINCREMENT, book_id INTEGER NOT NULL, user_id INTEGER, reason TEXT, status TEXT DEFAULT 'bekliyor', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    ''')
    ensure_column(db, 'users', 'district', 'TEXT')
    ensure_column(db, 'books', 'district', 'TEXT')
    ensure_column(db, 'ads', 'description', 'TEXT')
    ensure_column(db, 'ads', 'duration', 'INTEGER DEFAULT 5')
    ensure_column(db, 'ads', 'sort_order', 'INTEGER DEFAULT 0')
    admin = db.execute("SELECT id FROM users WHERE email=?", ('admin@kitapnerede.com',)).fetchone()
    if not admin:
        db.execute("INSERT INTO users (name,email,password_hash,city,district,role,bio) VALUES (?,?,?,?,?,?,?)", ('KitapNerede Yönetici','admin@kitapnerede.com',generate_password_hash('Admin123!'),'Samsun','Atakum','admin','Platform yöneticisi'))
    if not db.execute("SELECT id FROM ads LIMIT 1").fetchone():
        for title, placement in [('Orta alan reklamı','orta_banner'), ('Sol kenar reklamı','sol_kenar'), ('Sağ kenar reklamı','sag_kenar')]:
            db.execute("INSERT INTO ads (title,description,url,placement,duration,is_active) VALUES (?,?,?,?,5,1)", (title, 'KitapNerede reklam panosu', '#', placement))
    db.commit(); db.close()

@app.before_request
def database_setup_once():
    if not getattr(app, '_database_ready', False):
        init_db()
        app._database_ready = True


@app.before_request
def load_user():
    g.user = None
    if session.get('user_id'):
        g.user = query_one("SELECT * FROM users WHERE id=?", (session['user_id'],))
        if g.user:
            execute("UPDATE users SET last_seen=? WHERE id=?", (datetime.utcnow().isoformat(), g.user['id']))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not g.user:
            flash('Devam etmek için giriş yapmalısın.', 'uyari')
            return redirect(url_for('login', next=request.path))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not g.user or g.user['role'] != 'admin': abort(403)
        return fn(*args, **kwargs)
    return wrapper

@app.context_processor
def inject_globals():
    unread_count = 0
    if g.get('user'):
        unread_count = query_one("SELECT COUNT(*) c FROM messages WHERE receiver_id=? AND is_read=0", (g.user['id'],))['c']
    return dict(CATEGORIES=CATEGORIES, CONDITIONS=CONDITIONS, CITIES=CITIES, DISTRICTS=DISTRICTS, unread_count=unread_count,
                orta_reklamlar=query_all("SELECT * FROM ads WHERE is_active=1 AND placement='orta_banner' ORDER BY sort_order ASC, created_at DESC LIMIT 8"),
                sol_reklamlar=query_all("SELECT * FROM ads WHERE is_active=1 AND placement='sol_kenar' ORDER BY sort_order ASC, created_at DESC LIMIT 8"),
                sag_reklamlar=query_all("SELECT * FROM ads WHERE is_active=1 AND placement='sag_kenar' ORDER BY sort_order ASC, created_at DESC LIMIT 8"))

@app.route('/')
def index():
    q = request.args.get('q','').strip(); city = request.args.get('city','').strip(); district = request.args.get('district','').strip(); category = request.args.get('category','').strip(); donation = request.args.get('donation','').strip()
    sql = """SELECT books.*, users.name user_name, users.avatar user_avatar FROM books JOIN users ON users.id=books.user_id WHERE books.status='active'"""; params=[]
    if q:
        sql += " AND (books.title LIKE ? OR books.author LIKE ? OR books.description LIKE ?)"; like=f"%{q}%"; params += [like,like,like]
    if city: sql += " AND books.city=?"; params.append(city)
    if district: sql += " AND books.district=?"; params.append(district)
    if category: sql += " AND books.category=?"; params.append(category)
    if donation == '1': sql += " AND books.donation=1"
    sql += " ORDER BY books.created_at DESC LIMIT 80"
    books=query_all(sql, params)
    fav_ids=set()
    if g.user: fav_ids={r['book_id'] for r in query_all("SELECT book_id FROM favorites WHERE user_id=?", (g.user['id'],))}
    return render_template('index.html', books=books, fav_ids=fav_ids, filters=request.args)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').lower().strip(); password=request.form.get('password',''); city=request.form.get('city',''); district=request.form.get('district','')
        if not name or not email or len(password)<6:
            flash('Ad, e-posta ve en az 6 karakter şifre gerekli.', 'hata'); return redirect(url_for('register'))
        try:
            cur=execute("INSERT INTO users (name,email,password_hash,city,district) VALUES (?,?,?,?,?)", (name,email,generate_password_hash(password),city,district))
            session['user_id']=cur.lastrowid; flash('Hoş geldin. Profilim alanından hesabını güçlendirebilirsin.', 'basarili'); return redirect(url_for('profile'))
        except sqlite3.IntegrityError: flash('Bu e-posta zaten kayıtlı.', 'hata')
    return render_template('auth.html', mode='register')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email','').lower().strip(); password=request.form.get('password','')
        user=query_one("SELECT * FROM users WHERE email=?", (email,))
        if user and check_password_hash(user['password_hash'], password):
            session['user_id']=user['id']; flash('Giriş başarılı.', 'basarili'); return redirect(request.args.get('next') or url_for('profile'))
        flash('E-posta veya şifre hatalı.', 'hata')
    return render_template('auth.html', mode='login')

@app.route('/logout')
def logout(): session.clear(); flash('Çıkış yapıldı.', 'bilgi'); return redirect(url_for('index'))

@app.route('/profilim', methods=['GET','POST'])
@app.route('/profile', methods=['GET','POST'])
@login_required
def profile():
    if request.method=='POST':
        action=request.form.get('action')
        if action=='profile':
            avatar=save_upload(request.files.get('avatar'), 'profiles') or g.user['avatar']
            execute("UPDATE users SET name=?, city=?, district=?, bio=?, avatar=? WHERE id=?", (request.form.get('name','').strip(), request.form.get('city',''), request.form.get('district',''), request.form.get('bio','').strip(), avatar, g.user['id']))
            flash('Profil güncellendi.', 'basarili')
        elif action=='password':
            old=request.form.get('old_password',''); new=request.form.get('new_password','')
            if not check_password_hash(g.user['password_hash'], old): flash('Eski şifre doğru değil.', 'hata')
            elif len(new)<6: flash('Yeni şifre en az 6 karakter olmalı.', 'hata')
            else: execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(new), g.user['id'])); flash('Şifre değiştirildi.', 'basarili')
        return redirect(url_for('profile'))
    my_books=query_all("SELECT * FROM books WHERE user_id=? ORDER BY created_at DESC", (g.user['id'],))
    favs=query_all("SELECT books.*, users.name user_name FROM favorites JOIN books ON books.id=favorites.book_id JOIN users ON users.id=books.user_id WHERE favorites.user_id=? ORDER BY favorites.created_at DESC", (g.user['id'],))
    threads=query_all("""SELECT m.*, u.name other_name, u.avatar other_avatar, b.title book_title
        FROM messages m JOIN users u ON u.id = CASE WHEN m.sender_id=? THEN m.receiver_id ELSE m.sender_id END
        LEFT JOIN books b ON b.id=m.book_id
        WHERE m.id IN (SELECT MAX(id) FROM messages WHERE sender_id=? OR receiver_id=? GROUP BY MIN(sender_id, receiver_id), MAX(sender_id, receiver_id), COALESCE(book_id,0))
        ORDER BY m.created_at DESC""", (g.user['id'], g.user['id'], g.user['id']))
    return render_template('profile.html', my_books=my_books, favs=favs, threads=threads)

@app.route('/books/new', methods=['GET','POST'])
@login_required
def book_new():
    if request.method=='POST':
        title=request.form.get('title','').strip(); donation=1 if request.form.get('donation')=='1' else 0
        try: price=float((request.form.get('price') or '0').replace(',', '.'))
        except ValueError: price=0
        if not title: flash('Kitap adı zorunlu.', 'hata'); return redirect(url_for('book_new'))
        if not donation and price<=0: flash('Bağış değilse fiyat girmek zorundasın.', 'hata'); return redirect(url_for('book_new'))
        if donation: price=0
        image=save_upload(request.files.get('image'), 'books')
        execute("""INSERT INTO books (user_id,title,author,category,city,district,price,donation,book_condition,description,image)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""", (g.user['id'], title, request.form.get('author','').strip(), request.form.get('category',''), request.form.get('city',''), request.form.get('district',''), price, donation, request.form.get('book_condition',''), request.form.get('description','').strip(), image))
        flash('Kitap yayına alındı.', 'basarili'); return redirect(url_for('profile'))
    return render_template('book_form.html')

@app.route('/books/<int:book_id>')
def book_detail(book_id):
    book=query_one("""SELECT books.*, users.name user_name, users.avatar user_avatar, users.city user_city, users.district user_district, users.bio user_bio FROM books JOIN users ON users.id=books.user_id WHERE books.id=?""", (book_id,))
    if not book: abort(404)
    execute("UPDATE books SET view_count=view_count+1 WHERE id=?", (book_id,))
    is_fav=bool(g.user and query_one("SELECT 1 FROM favorites WHERE user_id=? AND book_id=?", (g.user['id'], book_id)))
    similar=query_all("SELECT * FROM books WHERE status='active' AND id!=? AND (category=? OR city=?) ORDER BY created_at DESC LIMIT 4", (book_id, book['category'], book['city']))
    return render_template('book_detail.html', book=book, is_fav=is_fav, similar=similar)

@app.route('/books/<int:book_id>/favorite', methods=['POST'])
@login_required
def favorite(book_id):
    if query_one("SELECT 1 FROM favorites WHERE user_id=? AND book_id=?", (g.user['id'], book_id)):
        execute("DELETE FROM favorites WHERE user_id=? AND book_id=?", (g.user['id'], book_id)); flash('Favorilerden çıkarıldı.', 'bilgi')
    else:
        execute("INSERT OR IGNORE INTO favorites (user_id,book_id) VALUES (?,?)", (g.user['id'], book_id)); flash('Favorilere eklendi.', 'basarili')
    return redirect(request.referrer or url_for('index'))

@app.route('/books/<int:book_id>/delete', methods=['POST'])
@login_required
def delete_book(book_id):
    book=query_one("SELECT * FROM books WHERE id=?", (book_id,))
    if not book or (book['user_id'] != g.user['id'] and g.user['role'] != 'admin'): abort(403)
    execute("UPDATE books SET status='pasif' WHERE id=?", (book_id,))
    flash('Kitap yayından kaldırıldı.', 'basarili')
    return redirect(url_for('profile') if g.user['role']!='admin' else url_for('admin'))

@app.route('/books/<int:book_id>/report', methods=['POST'])
@login_required
def report_book(book_id):
    book=query_one("SELECT * FROM books WHERE id=?", (book_id,))
    if not book: abort(404)
    reason=request.form.get('reason','').strip() or 'Sebep belirtilmedi'
    execute("INSERT INTO book_reports (book_id,user_id,reason) VALUES (?,?,?)", (book_id, g.user['id'], reason))
    flash('Şikayetin yönetime iletildi. Teşekkür ederiz.', 'basarili')
    return redirect(url_for('book_detail', book_id=book_id))

@app.route('/admin/reports/<int:report_id>/close', methods=['POST'])
@login_required
@admin_required
def close_report(report_id):
    execute("UPDATE book_reports SET status='incelendi' WHERE id=?", (report_id,))
    flash('Şikayet incelendi olarak işaretlendi.', 'bilgi')
    return redirect(url_for('admin'))

@app.route('/messages/<int:user_id>/<int:book_id>', methods=['GET','POST'])
@login_required
def conversation(user_id, book_id):
    other=query_one("SELECT * FROM users WHERE id=?", (user_id,)); book=query_one("SELECT * FROM books WHERE id=?", (book_id,)) if book_id else None
    if not other: abort(404)
    if request.method=='POST':
        body=request.form.get('body','').strip()
        if body: execute("INSERT INTO messages (sender_id,receiver_id,book_id,body) VALUES (?,?,?,?)", (g.user['id'], user_id, book_id or None, body))
        return redirect(url_for('conversation', user_id=user_id, book_id=book_id))
    execute("UPDATE messages SET is_read=1 WHERE receiver_id=? AND sender_id=? AND COALESCE(book_id,0)=?", (g.user['id'], user_id, book_id))
    msgs=query_all("""SELECT messages.*, s.name sender_name, s.avatar sender_avatar FROM messages JOIN users s ON s.id=messages.sender_id
       WHERE ((sender_id=? AND receiver_id=?) OR (sender_id=? AND receiver_id=?)) AND COALESCE(book_id,0)=? ORDER BY created_at ASC""", (g.user['id'], user_id, user_id, g.user['id'], book_id))
    return render_template('conversation.html', other=other, book=book, msgs=msgs)

@app.route('/admin')
@login_required
@admin_required
def admin():
    stats={'kullanici':query_one("SELECT COUNT(*) c FROM users")['c'], 'aktif':query_one("SELECT COUNT(*) c FROM users WHERE last_seen IS NOT NULL AND datetime(last_seen) > datetime('now','-15 minutes')")['c'], 'kitap':query_one("SELECT COUNT(*) c FROM books WHERE status='active'")['c'], 'mesaj':query_one("SELECT COUNT(*) c FROM messages")['c'], 'reklam':query_one("SELECT COUNT(*) c FROM ads WHERE is_active=1")['c'], 'sikayet':query_one("SELECT COUNT(*) c FROM book_reports WHERE status='bekliyor'")['c']}
    users=query_all("SELECT * FROM users ORDER BY created_at DESC LIMIT 20")
    books=query_all("SELECT books.*, users.name user_name FROM books JOIN users ON users.id=books.user_id ORDER BY books.created_at DESC LIMIT 30")
    ads=query_all("SELECT * FROM ads ORDER BY placement, sort_order ASC, created_at DESC")
    reports=query_all("""SELECT book_reports.*, books.title book_title, users.name reporter_name
                         FROM book_reports LEFT JOIN books ON books.id=book_reports.book_id
                         LEFT JOIN users ON users.id=book_reports.user_id
                         ORDER BY book_reports.created_at DESC LIMIT 30""")
    return render_template('admin.html', stats=stats, users=users, books=books, ads=ads, reports=reports)

@app.route('/admin/ads/new', methods=['POST'])
@login_required
@admin_required
def admin_ad_new():
    image=save_upload(request.files.get('image'), 'ads')
    try:
        duration=max(2, int(request.form.get('duration') or 5))
    except ValueError:
        duration=5
    try:
        sort_order=int(request.form.get('sort_order') or 0)
    except ValueError:
        sort_order=0
    execute("INSERT INTO ads (title,description,image,url,placement,duration,sort_order,is_active) VALUES (?,?,?,?,?,?,?,?)", (request.form.get('title','Reklam').strip() or 'Reklam', request.form.get('description','').strip(), image, request.form.get('url','#').strip() or '#', request.form.get('placement','orta_banner'), duration, sort_order, 1 if request.form.get('is_active') else 0))
    flash('Reklam panoya eklendi.', 'basarili'); return redirect(url_for('admin'))

@app.route('/admin/ads/<int:ad_id>/toggle', methods=['POST'])
@login_required
@admin_required
def ad_toggle(ad_id):
    execute("UPDATE ads SET is_active = CASE is_active WHEN 1 THEN 0 ELSE 1 END WHERE id=?", (ad_id,)); flash('Reklam durumu güncellendi.', 'bilgi'); return redirect(url_for('admin'))

@app.route('/admin/ads/<int:ad_id>/delete', methods=['POST'])
@login_required
@admin_required
def ad_delete(ad_id):
    ad = query_one("SELECT * FROM ads WHERE id=?", (ad_id,))
    if not ad:
        abort(404)
    execute("DELETE FROM ads WHERE id=?", (ad_id,))
    flash('Reklam tamamen silindi.', 'basarili')
    return redirect(url_for('admin'))

@app.errorhandler(403)
def forbidden(e): return render_template('error.html', code=403, message='Bu alana yetkin yok.'), 403
@app.errorhandler(404)
def not_found(e): return render_template('error.html', code=404, message='Sayfa bulunamadı.'), 404

with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True)
