import json
import time
import os
import requests

# ==========================================================
# 👑 哥，在这里填入你在可灵AI开放平台（Kling AI）申请的 API Key
# ==========================================================
API_KEY = "api-key-kling-jy6PXylb2lIfgocbMc1CnQ6nF3ldVdOkdFc0bvfGV_g"
BASE_URL = "https://api.klingai.com"  # 可灵官方API基地址

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def load_prompts():
    """读取同目录下的 prompts.json 任务清单"""
    with open("prompts.json", "r", encoding="utf-8") as f:
        return json.load(f)

def submit_task(scene):
    """向可灵 API 提交生成任务"""
    url = f"{BASE_URL}/{scene['api_endpoint']}"
    payload_data = {**scene['config'], **scene['payload']}
    
    try:
        response = requests.post(url, headers=headers, json=payload_data)
        if response.status_code == 200:
            res_json = response.json()
            task_id = res_json.get("data", {}).get("task_id")
            print(f"✅ [分镜 {scene['scene_id']}] 任务成功提交到可灵服务器！ID: {task_id}")
            return task_id
        else:
            print(f"❌ [分镜 {scene['scene_id']}] 提交失败！状态码: {response.status_code}, 原因: {response.text}")
    except Exception as e:
        print(f"💥 网络请求异常: {e}")
    return None

def wait_for_video(task_id):
    """黑灯监工：每隔 20 秒去可灵后台催一次进度，直到拿到视频下载链接"""
    url = f"{BASE_URL}/v1/videos/tasks/{task_id}"
    while True:
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                res_json = response.json()
                status = res_json.get("data", {}).get("task_status")
                
                if status == "SUCCESS":
                    video_url = res_json.get("data", {}).get("video_url")
                    print(f"🎉 卧槽哥！可灵画完了！成功拿到视频直链！")
                    return video_url
                elif status == "FAILED":
                    print(f"❌ 这一单被可灵拒绝了（可能触发了敏感词或算力不足）。")
                    return None
                else:
                    print(f"⏳ 可灵正在疯狂渲染中（当前状态: {status}）... 20秒后我再去催...")
            else:
                print(f"⚠️ 进度查询失败，错误码: {response.status_code}")
        except Exception as e:
            print(f"💥 查询状态发生异常: {e}")
        time.sleep(20)

def download_video(url, scene_id):
    """把热腾腾的视频文件直接存入本地 output 文件夹"""
    if not url:
        return
    os.makedirs("output", exist_ok=True)
    filename = f"output/scene_{scene_id}.mp4"
    print(f"📥 正在下载 [分镜 {scene_id}] 到本地路径: {filename} ...")
    
    res = requests.get(url, stream=True)
    with open(filename, "wb") as f:
        for chunk in res.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"🏁 [分镜 {scene_id}] 下载完毕！已安全落袋。")

def main():
    print("🚀 可灵 API 工业化批量生片流水线启动...")
    try:
        scenes = load_prompts()
    except FileNotFoundError:
        print("❌ 错误：没找到 prompts.json 文件！")
        return

    for scene in scenes:
        print(f"\n--------------------------------------------------")
        print(f"🎬 正在派单：微恐大片 - 核心分镜第 {scene['scene_id']} 场")
        
        task_id = submit_task(scene)
        if task_id:
            video_url = wait_for_video(task_id)
            download_video(video_url, scene['scene_id'])
            
        time.sleep(3)
    
    print("\n🏆🏆🏆 报告导演！全套 3 分钟微恐镜头已全部挂机生成并下载完毕！请进剪映收割！")

if __name__ == "__main__":
    main()
