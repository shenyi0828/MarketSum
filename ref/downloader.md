<thinking>用户现在需要批量下载B站某个UP主视频的CC字幕，首先得理清楚整个流程的关键点：获取UP主的所有视频BV号、获取每个视频的字幕文件链接、批量下载字幕。首先，得考虑用什么工具，比如Python脚本，因为批量操作需要自动化。然后，需要B站的API或者解析方法，因为直接爬可能有反爬，所以得用官方的API或者可靠的解析库。

首先，第一步是获取UP主的视频列表。B站有公开的API，比如通过UP主的mid（用户ID）获取视频列表，接口是https://api.bilibili.com/x/space/wbi/arc/search，需要处理WBI签名，这可能有点复杂，不过有现成的Python库可以用，比如bilibili-api-python，这个库已经封装了这些逻辑，方便调用。

然后，第二步是获取每个视频的CC字幕。每个视频的字幕信息可以通过视频的BV号获取，接口是https://api.bilibili.com/x/web-interface/view?bvid=xxx，里面会有subtitle信息，包含字幕的URL。或者用bilibili-api-python中的Video类，获取subtitle属性，里面有字幕文件的链接。

接下来，第三步是批量下载这些字幕文件。获取到字幕链接后，用requests库下载，保存为srt或者ass文件，因为CC字幕通常是json格式或者srt格式？不对，B站的CC字幕接口返回的是json格式的字幕数据，需要转换为srt格式吗？比如，字幕文件的链接是https://api.bilibili.com/x/player/v2?bvid=xxx，里面的subtitle中的subtitles列表，每个元素有subtitle_url，这个URL是json格式的字幕数据，可以下载后解析成srt格式。

然后，需要考虑反爬问题，比如需要cookie或者用户代理，因为B站的API可能需要登录状态或者验证，所以脚本中需要设置cookie，或者用bilibili-api-python库中的登录功能，比如通过扫二维码登录，获取凭证。

还要考虑批量处理的效率，比如多线程下载，但要注意不要触发反爬，所以可能需要限速或者间隔时间。

另外，需要处理异常情况，比如某个视频没有CC字幕，这时候要跳过，或者记录下来。

现在，整理步骤：

1. 安装必要的Python库：bilibili-api-python（用于调用B站API）、requests（下载文件）、json（解析字幕数据）、os（文件操作）、tqdm（进度条，可选）。

2. 获取UP主的mid：可以通过UP主的主页URL获取，比如https://space.bilibili.com/123456，mid就是123456。

3. 调用B站API获取UP主的所有视频BV号：用bilibili-api-python中的Space类，获取视频列表，遍历所有分页，收集所有BV号。

4. 对每个BV号，获取视频的字幕信息：用Video类，获取subtitle属性，里面的subtitles列表，每个元素有subtitle_url，这是字幕文件的链接。

5. 下载字幕文件：用requests.get下载subtitle_url对应的json文件，然后解析成srt格式（因为json格式的字幕需要转换为常见的srt字幕格式，方便使用）。

6. 保存字幕文件：以视频标题或者BV号命名，保存为srt文件，放在指定的文件夹中。

现在，具体的代码实现：

首先，安装库：
pip install bilibili-api-python requests tqdm

然后，编写脚本：

首先，导入库：
from bilibili_api import Credential, Space, Video
import requests
import json
import os
from tqdm import tqdm

然后，设置Credential，需要登录B站，获取cookie中的SESSDATA、 bili_jct、 buvid3，这些可以从浏览器的cookie中获取。比如：
credential = Credential(sessdata="你的SESSDATA", bili_jct="你的bili_jct", buvid3="你的buvid3")

然后，定义UP主的mid：
up_mid = 123456  # 替换成目标UP主的mid

然后，获取UP主的视频列表：
def get_up_videos(up_mid, credential):
    space = Space(up_mid, credential=credential)
    videos = []
    page = 1
    while True:
        try:
            res = space.get_video_list(page=page, sort_type=0)  # sort_type=0是按时间倒序
            if not res['list']['vlist']:
                break
            videos.extend(res['list']['vlist'])
            page += 1
        except Exception as e:
            print(f"获取视频列表失败，页数：{page}，错误：{e}")
            break
    return videos

然后，获取每个视频的字幕链接：
def get_video_subtitle(bvid, credential):
    try:
        video = Video(bvid=bvid, credential=credential)
        subtitle = video.get_subtitle()
        # 找中文CC字幕，通常subtitle['subtitles']中的第一个是中文
        if subtitle['subtitles']:
            return subtitle['subtitles'][0]['subtitle_url']
        else:
            return None
    except Exception as e:
        print(f"获取视频{bvid}字幕失败：{e}")
        return None

然后，下载字幕并转换为srt：
def download_subtitle(subtitle_url, save_path):
    try:
        res = requests.get(subtitle_url)
        res.raise_for_status()
        subtitle_json = res.json()
        # 转换json到srt
        srt_content = []
        for i, item in enumerate(subtitle_json['body'], 1):
            start = item['from']
            end = item['to']
            # 转换时间格式：秒转HH:MM:SS,mmm
            def sec_to_time(sec):
                h = int(sec // 3600)
                m = int((sec % 3600) // 60)
                s = int(sec % 60)
                ms = int((sec - int(sec)) * 1000)
                return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
            start_time = sec_to_time(start)
            end_time = sec_to_time(end)
            text = item['content']
            srt_content.append(f"{i}")
            srt_content.append(f"{start_time} --> {end_time}")
            srt_content.append(text)
            srt_content.append("")
        # 保存srt
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(srt_content))
        return True
    except Exception as e:
        print(f"下载或转换字幕失败：{e}")
        return False

然后，主流程：
def main():
    # 获取视频列表
    videos = get_up_videos(up_mid, credential)
    print(f"共获取到{len(videos)}个视频")
    # 创建保存目录
    save_dir = f"subtitle_{up_mid}"
    os.makedirs(save_dir, exist_ok=True)
    # 遍历视频下载字幕
    for video in tqdm(videos):
        bvid = video['bvid']
        title = video['title'].replace('/', '_').replace('\\', '_').replace(':', '_')  # 处理非法字符
        save_path = os.path.join(save_dir, f"{title}_{bvid}.srt")
        if os.path.exists(save_path):
            print(f"字幕已存在：{save_path}，跳过")
            continue
        # 获取字幕链接
        subtitle_url = get_video_subtitle(bvid, credential)
        if not subtitle_url:
            print(f"视频{title}({bvid})没有CC字幕，跳过")
            continue
        # 下载并转换
        if download_subtitle(subtitle_url, save_path):
            print(f"成功下载字幕：{save_path}")
        else:
            print(f"下载字幕失败：{title}({bvid})")

if __name__ == "__main__":
    main()

需要注意的问题：

1. Credential的获取：需要登录B站，在浏览器中打开B站，按F12打开开发者工具，找到Application->Cookies，找到SESSDATA、bili_jct、buvid3这三个值，复制过来。如果没有这些值，API调用可能会失败，因为B站的部分接口需要登录状态。

2. 反爬问题：B站的API有调用频率限制，如果批量获取太多视频，可能会被限制，所以可以考虑在循环中加入时间间隔，比如import time，在每个视频处理后加time.sleep(1)，避免过快调用。

3. 字幕的语言：有些视频可能有多个字幕，比如中文、英文，脚本中取第一个，可能需要调整，如果需要指定语言，可以检查subtitle['subtitles']中的'lan'字段，比如'lan'='zh-CN'是中文。

4. 视频标题的非法字符：保存文件时，标题中的/、\、:等字符会导致保存失败，所以需要替换成下划线或者其他合法字符。

5. 异常处理：脚本中加入了try-except块，但可能还有其他异常情况，比如网络错误、API返回格式变化，需要根据实际情况调整。

另外，如果不想用Python脚本，也可以用一些第三方工具，比如“Bilibili字幕下载器”，但这些工具可能存在安全风险，或者功能不全，批量处理的话还是Python脚本更灵活。

总结，批量下载B站UP主视频CC字幕的方案核心是：用API获取视频列表→获取每个视频的字幕链接→下载并转换为srt格式，关键是处理好B站的API调用和字幕格式转换。</thinking>

Searching要批量下载B站UP主视频的**CC字幕**（即官方字幕），核心思路是**通过B站API自动化获取视频列表→提取字幕链接→下载并转换为通用格式（如SRT）**。以下是**技术方案+工具实现**的完整指南，兼顾代码党和非代码用户需求。


### **一、方案核心逻辑**
B站的CC字幕存储在独立的JSON接口中，需通过以下步骤批量获取：
1. **获取UP主视频列表**：通过B站API拿到UP主的所有视频BV号（唯一标识）；
2. **提取字幕链接**：通过视频BV号调用API，获取对应视频的CC字幕下载链接；
3. **下载并转换格式**：将JSON格式的字幕转换为通用的SRT格式（方便剪辑/观看）；
4. **批量自动化**：用脚本循环执行上述步骤，实现无人值守下载。


### **二、具体实现（分「代码党」和「非代码党」）**


#### **（一）代码党：Python脚本方案（灵活可控）**
适合有编程基础的用户，可自定义逻辑（如筛选字幕语言、跳过已下载文件）。


##### **1. 准备工作**
- **安装依赖库**：  
  打开命令行，执行以下命令安装所需库：  
  ```bash
  pip install bilibili-api-python requests tqdm json
  ```
- **获取B站登录凭证**（关键！）：  
  需登录B站后，从浏览器Cookie中提取3个参数（用于调用API时通过身份验证）：  
  ① 打开B站首页，按`F12`→「开发者工具」→「Application」→「Cookies」；  
  ② 找到并复制`SESSDATA`、`bili_jct`、`buvid3`的值（注意隐私，不要泄露）。


##### **2. 完整Python脚本**
将以下代码保存为`bilibili_subtitle_downloader.py`，替换参数后运行：

```python
from bilibili_api import Credential, Space, Video
import requests
import json
import os
import time
from tqdm import tqdm

# ------------------- 配置参数 -------------------
# 1. 替换为你的B站登录凭证（从浏览器Cookie获取）
SESSDATA = "你的SESSDATA值"
BILI_JCT = "你的bili_jct值"
BUVID3 = "你的buvid3值"

# 2. 替换为目标UP主的mid（从UP主页URL获取，如https://space.bilibili.com/123456 → mid=123456）
UP_MID = 123456  

# 3. 字幕保存目录（自动创建）
SAVE_DIR = f"bilibili_subtitles_{UP_MID}"
# ------------------------------------------------

# 初始化身份验证
credential = Credential(sessdata=SESSDATA, bili_jct=BILI_JCT, buvid3=BUVID3)

def get_up_all_videos(up_mid: int) -> list:
    """获取UP主的所有视频（按时间倒序）"""
    space = Space(up_mid, credential=credential)
    videos = []
    page = 1
    while True:
        try:
            res = space.get_video_list(page=page, sort_type=0)  # sort_type=0按时间倒序
            vlist = res["list"]["vlist"]
            if not vlist:
                break  # 无更多视频，停止翻页
            videos.extend(vlist)
            page += 1
            time.sleep(0.5)  # 防止API调用过快被限制
        except Exception as e:
            print(f"获取视频列表失败（页数：{page}）：{e}")
            break
    return videos

def get_video_cc_subtitle(bvid: str) -> str:
    """获取视频的CC字幕下载链接（优先中文）"""
    try:
        video = Video(bvid=bvid, credential=credential)
        subtitle_info = video.get_subtitle()
        # 筛选中文CC字幕（lan="zh-CN"）
        for sub in subtitle_info["subtitles"]:
            if sub.get("lan") == "zh-CN":
                return sub["subtitle_url"]
        return None  # 无中文CC字幕
    except Exception as e:
        print(f"获取字幕失败（BV号：{bvid}）：{e}")
        return None

def json_to_srt(json_content: dict) -> str:
    """将B站JSON字幕转换为SRT格式"""
    srt_lines = []
    for idx, item in enumerate(json_content["body"], 1):
        # 转换时间格式：秒 → HH:MM:SS,mmm
        def sec2time(sec: float) -> str:
            h = int(sec // 3600)
            m = int((sec % 3600) // 60)
            s = int(sec % 60)
            ms = int((sec - int(sec)) * 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        
        start_time = sec2time(item["from"])
        end_time = sec2time(item["to"])
        content = item["content"].strip()
        # SRT格式：序号 → 时间轴 → 字幕内容 → 空行
        srt_lines.extend([str(idx), f"{start_time} --> {end_time}", content, ""])
    return "\n".join(srt_lines)

def download_and_save_subtitle(subtitle_url: str, save_path: str) -> bool:
    """下载字幕并转换为SRT格式保存"""
    try:
        # 下载JSON字幕
        res = requests.get(subtitle_url, timeout=10)
        res.raise_for_status()  # 若状态码不是200，抛出异常
        json_data = res.json()
        
        # 转换为SRT
        srt_content = json_to_srt(json_data)
        if not srt_content:
            print(f"字幕转换失败：{save_path}")
            return False
        
        # 保存SRT文件
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(srt_content)
        return True
    except Exception as e:
        print(f"下载/转换失败：{e}")
        return False

def main():
    # 1. 获取所有视频
    videos = get_up_all_videos(UP_MID)
    if not videos:
        print("未获取到任何视频！")
        return
    print(f"共获取到{len(videos)}个视频")
    
    # 2. 创建保存目录
    os.makedirs(SAVE_DIR, exist_ok=True)
    
    # 3. 批量下载字幕
    for video in tqdm(videos, desc="正在下载字幕"):
        bvid = video["bvid"]
        title = video["title"]
        # 处理文件名非法字符（避免保存失败）
        safe_title = title.replace("/", "_").replace("\\", "_").replace(":", "_").replace("*", "_")
        save_path = os.path.join(SAVE_DIR, f"{safe_title}_{bvid}.srt")
        
        # 跳过已存在的文件
        if os.path.exists(save_path):
            continue
        
        # 获取字幕链接
        subtitle_url = get_video_cc_subtitle(bvid)
        if not subtitle_url:
            print(f"跳过无CC字幕的视频：{title}（BV号：{bvid}）")
            continue
        
        # 下载并保存
        if download_and_save_subtitle(subtitle_url, save_path):
            print(f"成功下载：{save_path}")
        else:
            print(f"失败：{title}（BV号：{bvid}）")
        
        time.sleep(0.5)  # 控制下载速度

if __name__ == "__main__":
    main()
```

### **三、关键注意事项**
1. **API调用限制**：B站API有频率限制，脚本中加入了`time.sleep(0.5)`，若仍被限制，可延长间隔（如`time.sleep(1)`）。
2. **登录凭证有效期**：SESSDATA等Cookie值会过期，若脚本突然失败，需重新获取最新Cookie。
3. **字幕版权**：下载的字幕仅用于个人学习，请勿用于商业用途，遵守B站用户协议。
4. **特殊字符处理**：视频标题中的`/`、`\`、`:`等字符会导致保存失败，脚本中已用`_`替换，无需额外处理。


### **四、效果验证**
运行脚本后，会在当前目录生成一个以`subtitle_UP主mid`命名的文件夹，里面是**每个视频的SRT字幕文件**（命名格式：`视频标题_BV号.srt`），可直接用播放器（如PotPlayer）加载，或导入剪辑软件（如Pr、剪映）。


通过以上方案，可高效批量获取UP主的所有CC字幕，满足学习、剪辑等需求。如果是代码新手，建议先从**工具方案**入手，熟悉流程后再尝试脚本！