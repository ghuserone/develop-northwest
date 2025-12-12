import pandas as pd

# Republican China (1911-1949) province mapping
# This dictionary maps place names to their corresponding provinces during Republican era
republic_province_map = {
    # Major cities as their own administrative units
    '上海': '上海', # Shanghai was a special municipality during parts of Republican era
    '北京': '北京', # Beijing was a special municipality
    '北平': '北京', # Beiping (Beijing's name 1928-1949) 
    '天津': '天津', # Tianjin special municipality
    '重庆': '重庆', # Chongqing became a special municipality when it was wartime capital
    '南京': '南京', # Nanjing, capital of Republic of China (1927-1937, 1945-1949)
    '广州': '广州', # Guangzhou/Canton
    '武汉': '武汉', # Wuhan
    '西安': '西安', # Xi'an
    '兰州': '兰州', # Lanzhou
    
    # Other cities and their provinces
    '汉口': '湖北', # Hankou (part of modern Wuhan)
    '香港': '香港', # Hong Kong (British colony during Republican era)
    '长沙': '湖南', # Changsha
    '成都': '四川', # Chengdu
    '杭州': '浙江', # Hangzhou
    '福州': '福建', # Fuzhou
    '厦门': '福建', # Xiamen/Amoy
    '济南': '山东', # Jinan
    '青岛': '山东', # Qingdao
    '南昌': '江西', # Nanchang
    '哈尔滨': '黑龙江', # Harbin
    '长春': '吉林', # Changchun
    '沈阳': '辽宁', # Shenyang
    '大连': '辽宁', # Dalian
    '昆明': '云南', # Kunming
    '贵阳': '贵州', # Guiyang
    '乌鲁木齐': '新疆', # Urumqi
    '拉萨': '西藏', # Lhasa
    '银川': '宁夏', # Yinchuan
    '太原': '山西', # Taiyuan
    '郑州': '河南', # Zhengzhou
    '合肥': '安徽', # Hefei
    '安庆': '安徽', # Anqing
    '宝鸡': '陕西', # Baoji
    '开封': '河南', # Kaifeng
    '洛阳': '河南', # Luoyang
    '徐州': '江苏', # Xuzhou
    '苏州': '江苏', # Suzhou
    '无锡': '江苏', # Wuxi
    '南通': '江苏', # Nantong
    '扬州': '江苏', # Yangzhou
    '镇江': '江苏', # Zhenjiang
    '宁波': '浙江', # Ningbo
    '温州': '浙江', # Wenzhou
    '金华': '浙江', # Jinhua
    '嘉兴': '浙江', # Jiaxing
    '湖州': '浙江', # Huzhou
    '绍兴': '浙江', # Shaoxing
    '衢州': '浙江', # Quzhou
    '台州': '浙江', # Taizhou
    '丽水': '浙江', # Lishui
    '漳州': '福建', # Zhangzhou
    '泉州': '福建', # Quanzhou
    '莆田': '福建', # Putian
    '三明': '福建', # Sanming
    '南平': '福建', # Nanping
    '龙岩': '福建', # Longyan
    '宁德': '福建', # Ningde
    '潮州': '广东', # Chaozhou
    '汕头': '广东', # Shantou
    '佛山': '广东', # Foshan
    '江门': '广东', # Jiangmen
    '湛江': '广东', # Zhanjiang
    '茂名': '广东', # Maoming
    '肇庆': '广东', # Zhaoqing
    '惠州': '广东', # Huizhou
    '梅州': '广东', # Meizhou
    '汕尾': '广东', # Shanwei
    '河源': '广东', # Heyuan
    '阳江': '广东', # Yangjiang
    '清远': '广东', # Qingyuan
    '东莞': '广东', # Dongguan
    '中山': '广东', # Zhongshan
    '韶关': '广东', # Shaoguan
    '桂林': '广西', # Guilin
    '柳州': '广西', # Liuzhou
    '梧州': '广西', # Wuzhou
    '北海': '广西', # Beihai
    '防城港': '广西', # Fangchenggang
    '钦州': '广西', # Qinzhou
    '贵港': '广西', # Guigang
    '玉林': '广西', # Yulin
    '百色': '广西', # Baise
    '贺州': '广西', # Hezhou
    '河池': '广西', # Hechi
    '南宁': '广西', # Nanning
    '海口': '海南', # Haikou
    '三亚': '海南', # Sanya
    '宜昌': '湖北', # Yichang
    '襄阳': '湖北', # Xiangyang
    '荆州': '湖北', # Jingzhou
    '黄石': '湖北', # Huangshi
    '十堰': '湖北', # Shiyan
    '孝感': '湖北', # Xiaogan
    '荆门': '湖北', # Jingmen
    '鄂州': '湖北', # Ezhou
    '黄冈': '湖北', # Huanggang
    '咸宁': '湖北', # Xianning
    '常德': '湖南', # Changde
    '张家界': '湖南', # Zhangjiajie
    '益阳': '湖南', # Yiyang
    '衡阳': '湖南', # Hengyang
    '邵阳': '湖南', # Shaoyang
    '岳阳': '湖南', # Yueyang
    '株洲': '湖南', # Zhuzhou
    '湘潭': '湖南', # Xiangtan
    '郴州': '湖南', # Chenzhou
    '永州': '湖南', # Yongzhou
    '怀化': '湖南', # Huaihua
    '娄底': '湖南', # Loudi
    '吉安': '江西', # Ji'an
    '赣州': '江西', # Ganzhou
    '上饶': '江西', # Shangrao
    '萍乡': '江西', # Pingxiang
    '九江': '江西', # Jiujiang
    '抚州': '江西', # Fuzhou (Jiangxi)
    '宜春': '江西', # Yichun
    '鹰潭': '江西', # Yingtan
    '新余': '江西', # Xinyu
    '景德镇': '江西', # Jingdezhen
    '兖州': '山东', # Yanzhou
    '滕州': '山东', # Tengzhou
    '邹城': '山东', # Zoucheng
    '枣庄': '山东', # Zaozhuang
    '东营': '山东', # Dongying
    '烟台': '山东', # Yantai
    '潍坊': '山东', # Weifang
    '济宁': '山东', # Jining
    '泰安': '山东', # Tai'an
    '威海': '山东', # Weihai
    '日照': '山东', # Rizhao
    '莱芜': '山东', # Laiwu
    '临沂': '山东', # Linyi
    '德州': '山东', # Dezhou
    '聊城': '山东', # Liaocheng
    '滨州': '山东', # Binzhou
    '菏泽': '山东', # Heze
    '商丘': '河南', # Shangqiu
    '安阳': '河南', # Anyang
    '新乡': '河南', # Xinxiang
    '许昌': '河南', # Xuchang
    '平顶山': '河南', # Pingdingshan
    '信阳': '河南', # Xinyang
    '南阳': '河南', # Nanyang
    '焦作': '河南', # Jiaozuo
    '鹤壁': '河南', # Hebi
    '濮阳': '河南', # Puyang
    '周口': '河南', # Zhoukou
    '漯河': '河南', # Luohe
    '驻马店': '河南', # Zhumadian
    '三门峡': '河南', # Sanmenxia
    '大同': '山西', # Datong
    '阳泉': '山西', # Yangquan
    '长治': '山西', # Changzhi
    '晋城': '山西', # Jincheng
    '朔州': '山西', # Shuozhou
    '晋中': '山西', # Jinzhong
    '运城': '山西', # Yuncheng
    '忻州': '山西', # Xinzhou
    '临汾': '山西', # Linfen
    '吕梁': '山西', # Lüliang
    '呼和浩特': '内蒙古', # Hohhot
    '包头': '内蒙古', # Baotou
    '乌海': '内蒙古', # Wuhai
    '赤峰': '内蒙古', # Chifeng
    '通辽': '内蒙古', # Tongliao
    '鄂尔多斯': '内蒙古', # Ordos
    '呼伦贝尔': '内蒙古', # Hulunbuir
    '巴彦淖尔': '内蒙古', # Bayannur
    '乌兰察布': '内蒙古', # Ulanqab
    '锡林郭勒': '内蒙古', # Xilingol
    '阿拉善': '内蒙古', # Alxa
    '铜川': '陕西', # Tongchuan
    '渭南': '陕西', # Weinan
    '延安': '陕西', # Yan'an
    '汉中': '陕西', # Hanzhong
    '榆林': '陕西', # Yulin (Shaanxi)
    '安康': '陕西', # Ankang
    '商洛': '陕西', # Shangluo
    '嘉峪关': '甘肃', # Jiayuguan
    '金昌': '甘肃', # Jinchang
    '白银': '甘肃', # Baiyin
    '天水': '甘肃', # Tianshui
    '武威': '甘肃', # Wuwei
    '张掖': '甘肃', # Zhangye
    '平凉': '甘肃', # Pingliang
    '酒泉': '甘肃', # Jiuquan
    '庆阳': '甘肃', # Qingyang
    '定西': '甘肃', # Dingxi
    '陇南': '甘肃', # Longnan
    '临夏': '甘肃', # Linxia
    '甘南': '甘肃', # Gannan
    '西宁': '青海', # Xining
    '海东': '青海', # Haidong
    '海北': '青海', # Haibei
    '黄南': '青海', # Huangnan
    '海南': '青海', # Hainan (Qinghai)
    '果洛': '青海', # Golog
    '玉树': '青海', # Yushu
    '海西': '青海', # Haixi
    '石嘴山': '宁夏', # Shizuishan
    '吴忠': '宁夏', # Wuzhong
    '固原': '宁夏', # Guyuan
    '中卫': '宁夏', # Zhongwei
    '克拉玛依': '新疆', # Karamay
    '吐鲁番': '新疆', # Turpan
    '哈密': '新疆', # Hami
    '昌吉': '新疆', # Changji
    '博尔塔拉': '新疆', # Bortala
    '巴音郭楞': '新疆', # Bayingolin
    '阿克苏': '新疆', # Aksu
    '克孜勒苏': '新疆', # Kizilsu
    '喀什': '新疆', # Kashgar
    '和田': '新疆', # Hotan
    '伊犁': '新疆', # Ili
    '塔城': '新疆', # Tacheng
    '阿勒泰': '新疆', # Altay
    '石家庄': '河北', # Shijiazhuang
    '唐山': '河北', # Tangshan
    '秦皇岛': '河北', # Qinhuangdao
    '邯郸': '河北', # Handan
    '邢台': '河北', # Xingtai
    '保定': '河北', # Baoding
    '张家口': '河北', # Zhangjiakou
    '承德': '河北', # Chengde
    '沧州': '河北', # Cangzhou
    '廊坊': '河北', # Langfang
    '衡水': '河北', # Hengshui
    '绥化': '黑龙江', # Suihua
    '黑河': '黑龙江', # Heihe
    '大庆': '黑龙江', # Daqing
    '齐齐哈尔': '黑龙江', # Qiqihar
    '鸡西': '黑龙江', # Jixi
    '鹤岗': '黑龙江', # Hegang
    '双鸭山': '黑龙江', # Shuangyashan
    '伊春': '黑龙江', # Yichun (Heilongjiang)
    '佳木斯': '黑龙江', # Jiamusi
    '七台河': '黑龙江', # Qitaihe
    '牡丹江': '黑龙江', # Mudanjiang
    '四平': '吉林', # Siping
    '辽源': '吉林', # Liaoyuan
    '通化': '吉林', # Tonghua
    '白山': '吉林', # Baishan
    '松原': '吉林', # Songyuan
    '白城': '吉林', # Baicheng
    '延边': '吉林', # Yanbian
    '鞍山': '辽宁', # Anshan
    '抚顺': '辽宁', # Fushun
    '本溪': '辽宁', # Benxi
    '丹东': '辽宁', # Dandong
    '锦州': '辽宁', # Jinzhou
    '营口': '辽宁', # Yingkou
    '阜新': '辽宁', # Fuxin
    '辽阳': '辽宁', # Liaoyang
    '盘锦': '辽宁', # Panjin
    '铁岭': '辽宁', # Tieling
    '朝阳': '辽宁', # Chaoyang
    '葫芦岛': '辽宁', # Huludao
    '淮安': '江苏', # Huai'an
    '盐城': '江苏', # Yancheng
    '连云港': '江苏', # Lianyungang
    '泰州': '江苏', # Taizhou (Jiangsu)
    '宿迁': '江苏', # Suqian
    '芜湖': '安徽', # Wuhu
    '蚌埠': '安徽', # Bengbu
    '淮南': '安徽', # Huainan
    '马鞍山': '安徽', # Ma'anshan
    '淮北': '安徽', # Huaibei
    '铜陵': '安徽', # Tongling
    '安庆': '安徽', # Anqing
    '黄山': '安徽', # Huangshan
    '滁州': '安徽', # Chuzhou
    '阜阳': '安徽', # Fuyang
    '宿州': '安徽', # Suzhou (Anhui)
    '巢湖': '安徽', # Chaohu
    '六安': '安徽', # Lu'an
    '亳州': '安徽', # Bozhou
    '池州': '安徽', # Chizhou
    '宣城': '安徽', # Xuancheng
    '自贡': '四川', # Zigong
    '攀枝花': '四川', # Panzhihua
    '泸州': '四川', # Luzhou
    '德阳': '四川', # Deyang
    '绵阳': '四川', # Mianyang
    '广元': '四川', # Guangyuan
    '遂宁': '四川', # Suining
    '内江': '四川', # Neijiang
    '乐山': '四川', # Leshan
    '南充': '四川', # Nanchong
    '眉山': '四川', # Meishan
    '宜宾': '四川', # Yibin
    '广安': '四川', # Guang'an
    '达州': '四川', # Dazhou
    '雅安': '四川', # Ya'an
    '巴中': '四川', # Bazhong
    '资阳': '四川', # Ziyang
    '阿坝': '四川', # Aba
    '甘孜': '四川', # Garze
    '凉山': '四川', # Liangshan
    '六盘水': '贵州', # Liupanshui
    '遵义': '贵州', # Zunyi
    '安顺': '贵州', # Anshun
    '铜仁': '贵州', # Tongren
    '黔西南': '贵州', # Qianxinan
    '毕节': '贵州', # Bijie
    '黔东南': '贵州', # Qiandongnan
    '黔南': '贵州', # Qiannan
    '曲靖': '云南', # Qujing
    '玉溪': '云南', # Yuxi
    '保山': '云南', # Baoshan
    '昭通': '云南', # Zhaotong
    '丽江': '云南', # Lijiang
    '普洱': '云南', # Pu'er
    '临沧': '云南', # Lincang
    '楚雄': '云南', # Chuxiong
    '红河': '云南', # Honghe
    '文山': '云南', # Wenshan
    '西双版纳': '云南', # Xishuangbanna
    '大理': '云南', # Dali
    '德宏': '云南', # Dehong
    '怒江': '云南', # Nujiang
    '迪庆': '云南', # Diqing
    '拉萨': '西藏', # Lhasa
    '昌都': '西藏', # Qamdo
    '山南': '西藏', # Shannan
    '日喀则': '西藏', # Shigatse
    '那曲': '西藏', # Nagqu
    '阿里': '西藏', # Ngari
    '林芝': '西藏', # Nyingchi
    '不详': '不详', # Unknown
    '台北': '台湾', # Taipei
    '高雄': '台湾', # Kaohsiung
    '基隆': '台湾', # Keelung
    '台中': '台湾', # Taichung
    '台南': '台湾', # Tainan
    '新竹': '台湾', # Hsinchu
    '嘉义': '台湾', # Chiayi
    '北碚': '重庆', # Beibei
    '东京': '国外', # Tokyo (foreign)
    '纽约': '国外', # New York (foreign)
    '旧金山': '国外', # San Francisco (foreign)
    '伦敦': '国外', # London (foreign)
    '巴黎': '国外', # Paris (foreign)
    '柏林': '国外', # Berlin (foreign)
    '莫斯科': '国外', # Moscow (foreign)
    '芝加哥': '国外', # Chicago (foreign)
    
    # Adding mappings for previously unmapped places
    '赣县': '江西', # Ganxian, Jiangxi
    '昌黎': '河北', # Changli, Hebei
    '福建': '福建', # Fujian Province
    '辽宁': '辽宁', # Liaoning Province
    '浙江': '浙江', # Zhejiang Province
    '甘肃': '甘肃', # Gansu Province
    '江苏': '江苏', # Jiangsu Province
    '陕西': '陕西', # Shaanxi Province
    '贵州': '贵州', # Guizhou Province
    '河南': '河南', # Henan Province
    '黑龙江': '黑龙江', # Heilongjiang Province
    '衡山': '湖南', # Hengshan, Hunan
    '武昌': '湖北', # Wuchang, part of modern Wuhan, Hubei
    '湖南': '湖南', # Hunan Province
    '广东': '广东', # Guangdong Province
    '江西': '江西', # Jiangxi Province
    '绥远': '内蒙古', # Suiyuan, part of Inner Mongolia during Republican era
    '江阴': '江苏', # Jiangyin, Jiangsu
    '山西': '山西', # Shanxi Province
    '常州': '江苏', # Changzhou, Jiangsu
    '屯溪': '安徽', # Tunxi, Anhui
    '青海': '青海', # Qinghai Province
    '广西': '广西', # Guangxi Province
    '山东': '山东', # Shandong Province
    '四川': '四川', # Sichuan Province
    '奉化': '浙江', # Fenghua, Zhejiang
    '归绥': '内蒙古', # Guisui, old name for Hohhot, Inner Mongolia
    '康定': '四川', # Kangding, Sichuan
    '江油': '四川', # Jiangyou, Sichuan
    '新疆': '新疆', # Xinjiang Province
    '不详': '不详', # Unknown/Unspecified
    '巴县': '四川', # Ba County, Sichuan (now part of Chongqing)
    '安徽': '安徽', # Anhui Province
}

def process_multi_places(places):
    """Process publication places that contain multiple locations and return multiple provinces."""
    places_list = places.split(',')
    provinces = []
    
    # Map each place to its corresponding province
    for place in places_list:
        place = place.strip()
        province = republic_province_map.get(place, '不详')
        provinces.append(province)
    
    # Return comma-separated provinces
    return ','.join(provinces)

# Read the CSV file
df = pd.read_csv('raw_data.csv')

# Calculate the province mapping values
province_values = df['publication_place'].apply(
    lambda x: process_multi_places(x) if ',' in x else republic_province_map.get(x, '不详')
)

# Get the current column list
columns = list(df.columns)
# Find the position of publication_place
place_index = columns.index('publication_place')
# Insert publication_province right after publication_place
df.insert(place_index + 1, 'publication_province', province_values)

# Save the updated CSV file back to raw_data.csv
df.to_csv('raw_data.csv', index=False)

print("Province mapping complete. File updated: 'raw_data.csv'")

# Print statistics
# Need to split multi-province entries for accurate counting
all_provinces = []
for provinces in df['publication_province']:
    all_provinces.extend(provinces.split(','))
    
province_counts = pd.Series(all_provinces).value_counts()
print("\nProvince distribution:")
print(province_counts)

# Check if any places couldn't be mapped
unmapped_count = sum(1 for provinces in df['publication_province'] if '不详' in provinces)
if unmapped_count > 0:
    print(f"\nWarning: {unmapped_count} entries contain unmapped places.")
    
    # Find rows with unmapped places
    unmapped_places = []
    for place, province in zip(df['publication_place'], df['publication_province']):
        if '不详' in province:
            unmapped_places.append(place)
    
    print("Unmapped places:")
    print(set(unmapped_places))
