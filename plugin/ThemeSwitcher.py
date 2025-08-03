# -*- coding: utf-8 -*-

from flowlauncher import FlowLauncher, FlowLauncherAPI
import winreg
import subprocess

# 乱序匹配
def regex_match(query, targets):
    # 如果 query 的每个字符都在 targets 中出现，且出现次数相同或更少，则返回 True
    # 首先统计 query 中每个字符的出现次数
    query_count = {}
    for char in query:
        query_count[char] = query_count.get(char, 0) + 1

    # 然后统计 targets 中每个字符的出现次数
    for target in targets:
        target_count = {}
        for char in target:
            target_count[char] = target_count.get(char, 0) + 1

        # 最后比较两个字典
        for char, count in query_count.items():
            count_in_target = target_count.get(char, 0)
            if count_in_target < count or not target_count:
                continue
        return True

class ThemeSwitcher(FlowLauncher):
    current_theme = ""

    def get_current_theme(self):
        """获取当前Windows主题模式"""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                               r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            winreg.CloseKey(key)
            return "浅色" if value == 1 else "深色"
        except Exception:
            return "未知"

    def set_theme(self, theme_mode):
        """设置Windows主题模式"""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                               r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize", 
                               0, winreg.KEY_SET_VALUE)
            
            if theme_mode == "Light":
                winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, 1)
                # winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, 1)
            else:  # Dark
                winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, 0)
                # winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, 0)
            
            winreg.CloseKey(key)
            
            # 通知系统主题已更改
            subprocess.run(['rundll32.exe', 'user32.dll,UpdatePerUserSystemParameters'], 
                         shell=True, check=False)
            
            return True
        except Exception as e:
            return False

    def query(self, query):
        try:
            self.current_theme = self.get_current_theme()
            results = []

            if not query.strip():
                results.append({
                    "Title": "Toggle Windows App Theme",
                    "SubTitle": "当前主题: " + self.current_theme,
                    "IcoPath": "Images/{}.png".format(self.current_theme == "浅色" and "sun" or "moon"),
                    "ContextData": "ctxData",
                    "JsonRPCAction": {
                        "method": "switch_theme",
                        "parameters": [self.current_theme == "浅色" and "Dark" or "Light"]
                    }
                })
            else:
                if regex_match(query.lower(), ["light", "浅色"]):
                    results.append({
                        "Title": "light",
                        "SubTitle": "切换到浅色主题，只切换默认应用为浅色主题",
                        "IcoPath": "Images/sun.png",
                        "JsonRPCAction": {
                            "method": "switch_theme",
                            "parameters": ["Light"]
                        }
                    })
                elif regex_match(query.lower(), ["dark", "深色"]):
                    results.append({
                        "Title": "dark",
                        "SubTitle": "切换到深色主题，只切换默认应用为深色主题",
                        "IcoPath": "Images/moon.png",
                        "JsonRPCAction": {
                            "method": "switch_theme",
                            "parameters": ["Dark"]
                        }
                    })
            return results
        except Exception as e:
            # 如果出现异常，返回错误信息
            return [
                {
                    "Title": "Theme Switcher 错误",
                    "SubTitle": f"插件运行出错: {str(e)}",
                    "IcoPath": "Images/app.png"
                }
            ]

    def context_menu(self, data):
        results = []
        self.current_theme = self.get_current_theme()
        results.append({
            "Title": "当前主题: " + self.current_theme,
            "SubTitle": "当前主题: " + self.current_theme,
            "IcoPath": "Images/{}.png".format(self.current_theme == "浅色" and "sun" or "moon"),
        })
        results.append({
            "Title": "切换到浅色主题",
            "SubTitle": "只切换默认应用为浅色主题",
            "IcoPath": "Images/sun.png",
            "JsonRPCAction": {
                "method": "switch_theme",
                "parameters": ["Light"]
            }
        })
        results.append({
            "Title": "切换到深色主题",
            "SubTitle": "只切换默认应用为深色主题",
            "IcoPath": "Images/moon.png",
            "JsonRPCAction": {
                "method": "switch_theme",
                "parameters": ["Dark"]
            }
        })
        return results

    def switch_theme(self, theme_mode):
        """切换主题"""
        try:
            if theme_mode == self.get_current_theme():
                self.show_msg("无需切换", "当前已是{}模式".format(theme_mode))
                return
            success = self.set_theme(theme_mode)
            if success:
                theme_name = "深色" if theme_mode == "Dark" else "浅色"
                self.show_msg(f"主题已切换到{theme_name}模式", f"Windows应用主题已成功切换为{theme_name}模式")
            else:
                self.show_msg("切换失败", "无法切换主题，可能需要管理员权限")
        except Exception as e:
            self.show_msg("切换失败", f"发生错误: {str(e)}")

    def show_current_theme(self):
        """显示当前主题"""
        try:
            current = self.get_current_theme()
            self.show_msg("当前主题", f"Windows当前使用的是{current}模式")
        except Exception as e:
            self.show_msg("获取主题失败", f"无法获取当前主题: {str(e)}")

    def show_msg(self, title, subtitle=""):
        """显示消息通知"""
        try:
            # 使用 Flow Launcher API 显示消息
            FlowLauncherAPI.show_msg(title, subtitle)
        except Exception:
            # 如果 Flow Launcher API 不可用，则静默处理
            pass
