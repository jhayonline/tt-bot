import re
from os import system
from time import sleep

from selenium import webdriver
from selenium.common.exceptions import (
    ElementNotInteractableException,
    NoSuchElementException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class Bot:

    def __init__(self):
        system("cls || clear")
        self._print_banner()
        self.driver = self._init_driver()
        self.services = self._init_services()

    def start(self):
        self.driver.get("https://zefoy.com")

        sleep(2)
        self._handle_alert()

        self._solve_captcha()

        sleep(2)
        self.driver.refresh()
        sleep(2)
        self.driver.refresh()

        self._handle_alert()
        self._check_services_status()
        self.driver.minimize_window()

        self._print_services_list()
        service = self._choose_service()
        video_url = self._choose_video_url()

        self._start_service(service, video_url)

    def _print_banner(self):
        print("+--------------------------------------------------------+")
        print("|                                                        |")
        print("|   Made by : jhayonline                                 |")
        print("|   Github  : https://github.com/jhayonline/tt-bot   |")
        print("|                                                        |")
        print("+--------------------------------------------------------+")
        print("\n")

    def _init_driver(self):
        try:
            print("[~] Loading driver, please wait...")

            options = webdriver.FirefoxOptions()
            options.binary_location = "/usr/bin/firefox"
            options.set_preference("dom.webnotifications.enabled", False)
            options.set_preference("dom.push.enabled", False)

            # These must be set as Firefox binary args, not geckodriver args
            options.add_argument("--width=1200")
            options.add_argument("--height=900")

            service = webdriver.FirefoxService(log_output="geckodriver.log")
            service.path = "/usr/bin/geckodriver"

            driver = webdriver.Firefox(options=options, service=service)
            driver.set_page_load_timeout(30)

            print("[+] Driver loaded successfully\n")
            return driver

        except Exception as e:
            print("[x] Error loading driver:", e)
            exit(1)

    def _handle_alert(self):
        try:
            alert = self.driver.switch_to.alert
            print("[!] Alert detected:", alert.text)
            alert.dismiss()
            sleep(1)
        except:
            pass

    def _init_services(self):
        return {
            "followers": {
                "title": "Followers",
                "selector": "t-followers-button",
                "status": None,
            },
            "hearts": {
                "title": "Hearts",
                "selector": "t-hearts-button",
                "status": None,
            },
            "comments_hearts": {
                "title": "Comments Hearts",
                "selector": "t-chearts-button",
                "status": None,
            },
            "views": {
                "title": "Views",
                "selector": "t-views-button",
                "status": None,
            },
            "shares": {
                "title": "Shares",
                "selector": "t-shares-button",
                "status": None,
            },
            "favorites": {
                "title": "Favorites",
                "selector": "t-favorites-button",
                "status": None,
            },
            "live_stream": {
                "title": "Live Stream [VS+LIKES]",
                "selector": "t-livesteam-button",
                "status": None,
            },
        }

    def _solve_captcha(self):
        self._wait_for_element(By.TAG_NAME, "input")
        print("[~] Please complete the captcha")
        self._wait_for_element(By.LINK_TEXT, "Youtube")
        print("[+] Captcha completed successfully\n")

    def _check_services_status(self):
        for service in self.services:
            selector = self.services[service]["selector"]
            try:
                element = self.driver.find_element(By.CLASS_NAME, selector)
                if element.is_enabled():
                    self.services[service]["status"] = "[WORKING]"
                else:
                    self.services[service]["status"] = "[OFFLINE]"
            except NoSuchElementException:
                self.services[service]["status"] = "[OFFLINE]"

    def _print_services_list(self):
        for index, service in enumerate(self.services):
            title = self.services[service]["title"]
            status = self.services[service]["status"]
            print("[{}] {}".format(str(index + 1), title).ljust(30), status)
        print("\n")

    def _choose_service(self):
        while True:
            try:
                choice = int(input("[~] Choose an option : "))
            except ValueError:
                print("[!] Invalid input format. Please try again...\n")
                continue

            if choice in range(1, 8):
                key = list(self.services.keys())[choice - 1]
                if self.services[key]["status"] == "[OFFLINE]":
                    print("[!] Service is offline. Please choose another...\n")
                    continue
                print("[+] You have chosen {}\n".format(self.services[key]["title"]))
                break
            else:
                print("[!] No service found with this number\n")

        return key

    def _choose_video_url(self):
        video_url = input("[~] Video URL : ")
        print("\n")
        return video_url

    def _safe_click(self, element):
        """Scroll into view then click; fall back to JS click if intercepted."""
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', inline: 'center'});",
            element,
        )
        sleep(0.5)
        try:
            element.click()
        except ElementNotInteractableException:
            self.driver.execute_script("arguments[0].click();", element)

    def _start_service(self, service, video_url):
        # Restore window in case it was minimized
        self.driver.maximize_window()
        sleep(1)

        # Click the service button
        service_btn = self._wait_for_element(
            By.CLASS_NAME, self.services[service]["selector"]
        )
        self._safe_click(service_btn)
        sleep(1)

        # Get the active service container
        container = self._wait_for_element(
            By.CSS_SELECTOR, "div.col-sm-5.col-xs-12.p-1.container:not(.nonec)"
        )

        # Fill in the video URL
        input_element = container.find_element(By.TAG_NAME, "input")
        input_element.clear()
        input_element.send_keys(video_url)

        while True:
            # Click Search
            search_btn = container.find_element(
                By.CSS_SELECTOR, "button.btn.btn-primary"
            )
            self._safe_click(search_btn)
            sleep(3)

            # Click Submit if present
            try:
                submit_btn = container.find_element(
                    By.CSS_SELECTOR, "button.btn.btn-dark"
                )
                self._safe_click(submit_btn)
                print(
                    "[~] {} sent successfully".format(self.services[service]["title"])
                )
            except NoSuchElementException:
                pass

            sleep(3)

            remaining_time = self._compute_remaining_time(container)
            if remaining_time is not None:
                minutes = remaining_time // 60
                seconds = remaining_time - minutes * 60
                print("[~] Sleeping for {} minutes {} seconds".format(minutes, seconds))
                sleep(remaining_time)

            print("\n")

    def _compute_remaining_time(self, container):
        try:
            element = container.find_element(By.CSS_SELECTOR, "span.br")
            text = element.text

            if "Please wait" in text:
                [minutes, seconds] = re.findall(r"\d+", text)
                return int(minutes) * 60 + int(seconds) + 5
            else:
                print("NO TIME")
                return None
        except NoSuchElementException:
            print("NO ELEMENT")
            return None

    def _wait_for_element(self, by, value):
        while True:
            try:
                return self.driver.find_element(by, value)
            except NoSuchElementException:
                sleep(1)


if __name__ == "__main__":
    bot = Bot()
    bot.start()
