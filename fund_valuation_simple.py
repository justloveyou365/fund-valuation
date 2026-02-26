#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基金实时估值查询工具 - 简化版 (易打包)
移除复杂的自定义组件,使用标准 Kivy 控件
"""

import requests
import json
import os
from datetime import datetime
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.properties import StringProperty
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window

# 设置窗口大小(开发用)
Window.size = (400, 700)

# ==================== 数据查询 ====================

class FundQuery:
    """基金数据查询"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_fund_info(self, code):
        """获取基金信息"""
        try:
            url = f"http://fundgz.1234567.com.cn/js/{code}.js"
            r = requests.get(url, headers=self.headers, timeout=10)
            if r.status_code == 200:
                text = r.text.strip()
                if text.startswith('jsonpgz(') and text.endswith(');'):
                    return json.loads(text[8:-2])
        except:
            pass
        return None
    
    def search_funds(self, keyword):
        """搜索基金"""
        try:
            url = f"http://fundsuggest.eastmoney.com/FundSearch/api/FundSearchAPI.ashx?m=1&k={keyword}"
            r = requests.get(url, headers=self.headers, timeout=10)
            if r.status_code == 200:
                data = r.json()
                return data.get('Datas', [])[:10]
        except:
            pass
        return []

# ==================== 查询界面 ====================

class QueryScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.query = FundQuery()
        self.current_fund = None
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 标题
        self.layout.add_widget(Label(
            text='📊 基金查询',
            font_size=24,
            size_hint_y=None,
            height=50
        ))
        
        # 代码输入
        self.layout.add_widget(Label(text='基金代码:', size_hint_y=None, height=30))
        self.code_input = TextInput(
            hint_text='输入代码,如 000001',
            size_hint_y=None,
            height=50
        )
        self.layout.add_widget(self.code_input)
        
        # 查询按钮
        query_btn = Button(
            text='查询',
            size_hint_y=None,
            height=50,
            background_color=[0.3, 0.56, 0.89, 1]
        )
        query_btn.bind(on_press=self.query_fund)
        self.layout.add_widget(query_btn)
        
        # 添加自选按钮
        add_btn = Button(
            text='⭐ 添加自选',
            size_hint_y=None,
            height=50,
            background_color=[1, 0.6, 0, 1]
        )
        add_btn.bind(on_press=self.add_to_favorite)
        self.layout.add_widget(add_btn)
        
        # 搜索框
        self.layout.add_widget(Label(text='搜索基金:', size_hint_y=None, height=30))
        self.search_input = TextInput(
            hint_text='输入关键词,如 易方达',
            size_hint_y=None,
            height=50
        )
        self.layout.add_widget(self.search_input)
        
        # 搜索按钮
        search_btn = Button(
            text='🔍 搜索',
            size_hint_y=None,
            height=50,
            background_color=[0.3, 0.56, 0.89, 1]
        )
        search_btn.bind(on_press=self.search_fund)
        self.layout.add_widget(search_btn)
        
        # 结果显示
        scroll = ScrollView()
        self.result_layout = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        self.result_layout.bind(minimum_height=self.result_layout.setter('height'))
        scroll.add_widget(self.result_layout)
        self.layout.add_widget(scroll)
        
        self.add_widget(self.layout)
    
    def query_fund(self, instance):
        code = self.code_input.text.strip()
        if not code:
            self.show_popup('提示', '请输入基金代码')
            return
        
        self.result_layout.clear_widgets()
        self.result_layout.add_widget(Label(text='查询中...', size_hint_y=None, height=50))
        
        Clock.schedule_once(lambda dt: self._do_query(code), 0.1)
    
    def _do_query(self, code):
        info = self.query.get_fund_info(code)
        self.result_layout.clear_widgets()
        
        if not info:
            self.result_layout.add_widget(Label(
                text='未找到基金信息',
                size_hint_y=None,
                height=50
            ))
            return
        
        self.current_fund = info
        
        # 显示结果
        growth = float(info.get('gszzl', 0))
        growth_text = f"{growth:+.2f}%"
        growth_color = [0.91, 0.3, 0.24, 1] if growth > 0 else [0.15, 0.68, 0.38, 1] if growth < 0 else [0.3, 0.3, 0.3, 1]
        
        self.result_layout.add_widget(Label(
            text=info['name'],
            font_size=20,
            size_hint_y=None,
            height=40
        ))
        
        self.result_layout.add_widget(Label(
            text=f"代码: {info['fundcode']}",
            size_hint_y=None,
            height=30
        ))
        
        self.result_layout.add_widget(Label(
            text=f"昨日净值: {info['dwjz']} 元",
            size_hint_y=None,
            height=30
        ))
        
        self.result_layout.add_widget(Label(
            text=f"今日估值: {info['gsz']} 元",
            font_size=18,
            size_hint_y=None,
            height=30
        ))
        
        self.result_layout.add_widget(Label(
            text=f"涨跌幅: {growth_text}",
            font_size=16,
            color=growth_color,
            size_hint_y=None,
            height=30
        ))
        
        self.result_layout.add_widget(Label(
            text=f"更新时间: {info['gztime']}",
            size_hint_y=None,
            height=30
        ))
    
    def search_fund(self, instance):
        keyword = self.search_input.text.strip()
        if not keyword:
            self.show_popup('提示', '请输入搜索关键词')
            return
        
        self.result_layout.clear_widgets()
        self.result_layout.add_widget(Label(text='搜索中...', size_hint_y=None, height=50))
        
        Clock.schedule_once(lambda dt: self._do_search(keyword), 0.1)
    
    def _do_search(self, keyword):
        funds = self.query.search_funds(keyword)
        self.result_layout.clear_widgets()
        
        if not funds:
            self.result_layout.add_widget(Label(
                text='未找到相关基金',
                size_hint_y=None,
                height=50
            ))
            return
        
        for fund in funds:
            box = BoxLayout(
                orientation='vertical',
                size_hint_y=None,
                height=60,
                padding=10
            )
            box.add_widget(Label(text=fund[2], font_size=14, size_hint_y=None, height=30))
            box.add_widget(Label(text=f"{fund[0]} | {fund[3]}", font_size=12, size_hint_y=None, height=20))
            
            btn = Button(
                text='查看',
                size_hint_y=None,
                height=30
            )
            btn.bind(on_press=lambda x, c=fund[0]: self._select_fund(c))
            
            self.result_layout.add_widget(box)
            self.result_layout.add_widget(btn)
    
    def _select_fund(self, code):
        self.code_input.text = code
        self.query_fund(None)
    
    def add_to_favorite(self, instance):
        if not self.current_fund:
            self.show_popup('提示', '请先查询基金')
            return
        
        app = App.get_running_app()
        fund_data = {
            'code': self.current_fund['fundcode'],
            'name': self.current_fund['name'],
            'shares': 1000,
            'cost_nav': 1.0000
        }
        
        for f in app.favorites:
            if f['code'] == fund_data['code']:
                self.show_popup('提示', '已在自选中')
                return
        
        app.favorites.append(fund_data)
        app.save_favorites()
        self.show_popup('成功', '添加成功')
    
    def show_popup(self, title, text):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        content.add_widget(Label(text=text))
        btn = Button(text='确定', size_hint_y=None, height=40)
        content.add_widget(btn)
        popup = Popup(title=title, content=content, size_hint=(0.8, 0.3))
        btn.bind(on_press=popup.dismiss)
        popup.open()

# ==================== 自选界面 ====================

class FavoriteScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.query = FundQuery()
        self.layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # 标题和按钮
        header = BoxLayout(size_hint_y=None, height=50, spacing=10)
        header.add_widget(Label(text='⭐ 自选基金', font_size=24))
        refresh_btn = Button(text='刷新', width=100, size_hint_x=None)
        refresh_btn.bind(on_press=self.refresh)
        header.add_widget(refresh_btn)
        self.layout.add_widget(header)
        
        # 总览
        self.summary = Label(
            text='暂无数据',
            size_hint_y=None,
            height=80,
            font_size=14
        )
        self.layout.add_widget(self.summary)
        
        # 基金列表
        scroll = ScrollView()
        self.funds_layout = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        self.funds_layout.bind(minimum_height=self.funds_layout.setter('height'))
        scroll.add_widget(self.funds_layout)
        self.layout.add_widget(scroll)
        
        self.add_widget(self.layout)
    
    def on_enter(self):
        self.refresh(None)
    
    def refresh(self, instance):
        app = App.get_running_app()
        self.funds_layout.clear_widgets()
        
        if not app.favorites:
            self.funds_layout.add_widget(Label(text='暂无自选', size_hint_y=None, height=50))
            self.summary.text = '暂无数据'
            return
        
        self.summary.text = '刷新中...'
        Clock.schedule_once(self._do_refresh, 0.1)
    
    def _do_refresh(self, dt):
        app = App.get_running_app()
        self.funds_layout.clear_widgets()
        
        total_cost = 0
        total_value = 0
        total_profit = 0
        
        for fund in app.favorites:
            info = self.query.get_fund_info(fund['code'])
            
            if info:
                try:
                    nav = float(info['dwjz'])
                    cost = fund['shares'] * fund['cost_nav']
                    value = fund['shares'] * nav
                    profit = value - cost
                    
                    total_cost += cost
                    total_value += value
                    total_profit += profit
                    
                    growth = float(info.get('gszzl', 0))
                    growth_color = [0.91, 0.3, 0.24, 1] if growth > 0 else [0.15, 0.68, 0.38, 1] if growth < 0 else [0.3, 0.3, 0.3, 1]
                    
                    box = BoxLayout(
                        orientation='vertical',
                        size_hint_y=None,
                        height=100,
                        padding=10,
                        spacing=5
                    )
                    box.add_widget(Label(text=info['name'], font_size=14, size_hint_y=None, height=25))
                    box.add_widget(Label(text=f"净值: {info['dwjz']}  涨跌: {growth:+.2f}%", color=growth_color, size_hint_y=None, height=25))
                    box.add_widget(Label(text=f"盈亏: ¥{profit:.2f}", size_hint_y=None, height=25))
                    
                    btn = Button(text='删除', size_hint_y=None, height=25)
                    btn.bind(on_press=lambda x, c=fund['code']: self._delete(c))
                    box.add_widget(btn)
                    
                    self.funds_layout.add_widget(box)
                except:
                    pass
            else:
                box = BoxLayout(
                    orientation='vertical',
                    size_hint_y=None,
                    height=80,
                    padding=10
                )
                box.add_widget(Label(text=f"基金{fund['code']} (查询失败)", size_hint_y=None, height=40))
                
                btn = Button(text='删除', size_hint_y=None, height=30)
                btn.bind(on_press=lambda x, c=fund['code']: self._delete(c))
                box.add_widget(btn)
                
                self.funds_layout.add_widget(box)
        
        # 更新总览
        if total_cost > 0:
            profit_rate = (total_profit / total_cost) * 100
            self.summary.text = f"总投入: ¥{total_cost:.2f}  当前: ¥{total_value:.2f}  盈亏: ¥{total_profit:.2f} ({profit_rate:+.2f}%)"
        else:
            self.summary.text = '暂无可用数据'
    
    def _delete(self, code):
        app = App.get_running_app()
        app.favorites = [f for f in app.favorites if f['code'] != code]
        app.save_favorites()
        self.refresh(None)

# ==================== 主应用 ====================

class FundApp(App):
    def build(self):
        self.favorites = self.load_favorites()
        
        # 屏幕管理器
        sm = ScreenManager()
        sm.add_widget(QueryScreen(name='query'))
        sm.add_widget(FavoriteScreen(name='favorite'))
        
        # 主布局
        main = BoxLayout(orientation='vertical')
        
        # 顶部
        header = BoxLayout(size_hint_y=None, height=50, padding=10)
        header.add_widget(Label(text='基金估值查询', font_size=20, bold=True))
        main.add_widget(header)
        
        # 内容
        main.add_widget(sm)
        
        # 导航
        nav = BoxLayout(size_hint_y=None, height=50, spacing=5, padding=5)
        query_btn = Button(text='📊 查询')
        query_btn.bind(on_press=lambda x: setattr(sm, 'current', 'query'))
        fav_btn = Button(text='⭐ 自选')
        fav_btn.bind(on_press=lambda x: setattr(sm, 'current', 'favorite'))
        nav.add_widget(query_btn)
        nav.add_widget(fav_btn)
        main.add_widget(nav)
        
        return main
    
    def load_favorites(self):
        try:
            data_file = os.path.join(os.path.expanduser('~'), 'fund_data.json')
            if os.path.exists(data_file):
                with open(data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return []
    
    def save_favorites(self):
        try:
            data_file = os.path.join(os.path.expanduser('~'), 'fund_data.json')
            with open(data_file, 'w', encoding='utf-8') as f:
                json.dump(self.favorites, f, ensure_ascii=False, indent=2)
        except:
            pass

if __name__ == '__main__':
    FundApp().run()
