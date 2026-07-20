import logging
import os


LOG_DIRECTORY = "app/logs"

os.makedirs(LOG_DIRECTORY,exist_ok=True)


logging.basicConfig(

    level=logging.INFO,

    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    ),

    handlers=[

        logging.FileHandler("app/logs/app.log"),

        logging.StreamHandler()
    ]
)


logger = logging.getLogger(
    "school_teacher_portal"
)