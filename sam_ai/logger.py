import logging
import os
from colorama import Fore, Style, init

init(autoreset=True)

class Logger:
    def __init__(self, name="SamAI", log_file="system.log"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # File Handler
        log_path = os.path.join("logs", log_file)
        # Ensure log directory exists (handled by Config usually, but good to be safe)
        os.makedirs("logs", exist_ok=True)
        
        file_handler = logging.FileHandler(log_path)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Console Handler (Optional, for debugging)
        # console_handler = logging.StreamHandler()
        # console_handler.setFormatter(formatter)
        # self.logger.addHandler(console_handler)

    def log(self, message, level="INFO"):
        if level == "INFO":
            self.logger.info(message)
            print(f"{Fore.GREEN}[INFO] {message}{Style.RESET_ALL}")
        elif level == "WARNING":
            self.logger.warning(message)
            print(f"{Fore.YELLOW}[WARNING] {message}{Style.RESET_ALL}")
        elif level == "ERROR":
            self.logger.error(message)
            print(f"{Fore.RED}[ERROR] {message}{Style.RESET_ALL}")
        elif level == "DEBUG":
            self.logger.debug(message)
            # print(f"{Fore.BLUE}[DEBUG] {message}{Style.RESET_ALL}")

sys_logger = Logger()
