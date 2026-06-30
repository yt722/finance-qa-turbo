# 日志工具配置
import logging
import os

# 创建logs目录（避免日志文件保存失败）
os.makedirs("./logs", exist_ok=True)

# 配置日志格式
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("./logs/qa_system.log", encoding="utf-8"),
        logging.StreamHandler()  # 同时输出到控制台
    ]
)

# 创建logger实例
logger = logging.getLogger("multi_agent_qa")