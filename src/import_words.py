from core.word_database import WordDatabase
from utils.path_helper import get_resource_path
import os

def parse_word_list(text: str) -> dict:
    """解析单词列表文本"""
    result = {}
    current_grade = ""
    current_semester = 0
    
    for line in text.split('\n'):
        line = line.strip()
        if not line:
            continue
            
        if "年级" in line:
            current_grade = line.split('年级')[0] + "年级"
            current_semester = 1 if "上册" in line else 2
            result[(current_grade, current_semester)] = []
            continue
            
        # 解析单词和释义
        word_pairs = line.split('；')
        for pair in word_pairs:
            if not pair.strip():
                continue
            parts = pair.strip().split(' ', 1)
            if len(parts) == 2:
                result[(current_grade, current_semester)].append((parts[0], parts[1]))
                
    return result

def import_words():
    """导入单词到数据库"""
    # 确保数据目录存在
    db_path = get_resource_path("data/words.db")
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    word_data = """一年级上册
moon 月亮；ear 耳朵；star 星星；foot 脚；night 晚上；knee 膝盖；lake 湖；bed 床；house 房子；coat 外套；boat 船；box 盒子；key 钥匙；book 书；gate 大门；pen 钢笔；car 汽车；card 卡片；kite 风筝；UFO 飞船；girl 女孩；hut 小屋；uniform 制服；wood 木材；bike 自行车；skirt 裙子；bag 包；bird 鸟；cake 蛋糕；deer 鹿；dish 盘子；bee 蜜蜂；nut 坚果；cat 猫；cup 杯子；dog 狗；spoon 勺子；mouse 老鼠；eye 眼睛；fish 鱼
一年级下册
cap 鸭舌帽；tiger 老虎；head 头；zoo 动物园；snake 蛇；nose 鼻子；elephant 大象；hair 头发；zebra 斑马；vest 背心；monkey 猴子；wall 墙；lion 狮子；yard 院子；fox 狐狸；window 窗户；king 国王；ball 球；queen 皇后；oil 石油；van 货车；apple 苹果；leaf 叶子；river 河；ice 冰；ox 牛；banana 香蕉；duck 鸭子；ice cream 冰激凌；egg 鸡蛋；orange 橙子；kitten 小猫；peach 桃子；rabbit 兔子；yogurt 酸奶；cow 奶牛；grapes 葡萄；ship 船；juice 果汁；map 地图；net 网；flag 旗帜；panda 熊猫；desk 课桌
二年级上册
what 什么；day 天，日；grandma 祖母，外祖母；it 它；grandpa 祖父，外祖父；Tuesday 星期二；or 或；I 我（主格）；is 是（第三人称单数）；Wednesday 星期三；eleven 十一；go 去；his 他的；on 在…… 上；her 她的；are 是（be 动词复数）；how many 多少；in 在…… 里；pig 猪；a 一；your 你的；week 星期；sixteen 十六；do 做；my 我的；you 你（主格、宾格）；cow 奶牛；park 公园；nineteen 十九；class 课，班级；our 我们的；we 我们（主格）；two 二；to 往；three 三；the（指已提到的人或事物）；after 在…… 之后；Sunday 星期天；elephant 大象；zoo 动物园；yes 是；Saturday 星期六；four 四
二年级下册
time 时间；evening 傍晚，晚上；o'clock 点钟；room 房间；nice 令人愉快的；love 爱；when 什么时候；bed 床；five 五；thirty 三十；chair 椅子；home 家；sit 坐；fifty 五十；kitchen 厨房；nine 九；fridge 电冰箱；twenty 二十；table 桌子；sleep 睡觉；bathroom 卫生间；good 好的；want 想要；one 一；call 打电话；dad 爸爸；mum 妈妈；for 为；phone 电话；bread 面包；where 在哪里；milk 牛奶；shirt 衬衫；egg 鸡蛋；find 找到；coat 上衣；fish 鱼；sofa 沙发；rice 米饭；noodle 面条；down 向下；that 那，那个；ice cream 冰激凌；schoolbag 书包；back 回来；shorts 短裤；hungry 饥饿的；not 不；hello 你好；dear 亲爱的；trousers 长裤；orange 橙子；how 怎样；vegetable 蔬菜；bus 公共汽车；by 乘；green 绿色的；car 小汽车；white 白色的；work 工作；snow 雪；she 她（主格）；cool 凉爽的；bike 自行车；cold 冷的；he 他（主格）；make 做；come 来；taxi 出租车；spring 春天；they 他们；sky 天空；blue 蓝色的
三年级上册
boy 男孩；December 十二月；girl 女孩；date 日期；Miss 小姐（未婚）；today 今天；first 第一；thirteenth 第十三；September 九月；football 足球；second 第二；seventeenth 第十七；third 第三；eighteenth 第十八；fourth 第四；nineteenth 第十九；pupil 小学生；sport 运动；hi 嗨；run 跑；name 名字；race 赛跑，比赛；fifth 第五；high 高的；seventh 第七；jump 跳跃；teacher 老师；January 一月；card 卡片；tenth 第十；March 三月；eighth 第八；February 二月；month 月；every 每个的；October 十月；April 四月；eleventh 第十一；August 八月；November 十一月；born 出生的；right 正确的；May 五月；twelfth 第十二；June 六月；fifteenth 第十五；sixty 六十；fourteenth 第十四；ruler 尺子；How old...? 多大；forty 四十；July 七月；thirty 三十；weather 天气；blackboard 黑板；like 像；seventy 七十；sunny 阳光充足的；eighty 八十；nice 好的；ninety 九十；warm 温暖的；hundred 一百；hot 热的；holiday 假日；cold 冷的；Christmas 圣诞节；cool 凉爽的；know 知道；rainy 多雨的；Chinese 中国的；can 可以；ball 球"""
    
    db = WordDatabase(db_path)
    word_dict = parse_word_list(word_data)
    
    for (grade, semester), words in word_dict.items():
        print(f"正在导入{grade}{('上' if semester == 1 else '下')}册单词...")
        db.add_words(grade, semester, words)
        print(f"已导入 {len(words)} 个单词")
        
if __name__ == "__main__":
    import_words()