r'''
我需要你从下面的 PDF 内容中提取所有题目和答案，生成一个 JSON 文件。

## 提取规则

1. 每个题目（Vraag）生成一个 JSON 对象，包含：
   - "id": 题号，如 "Vraag 1"
   - "score": 分值，如 "maximumscore 3"
   - "introductie": 该题独立的背景介绍文字（如果有的话）
   - "answer": 答案内容（从 correctievoorschrift 中提取）

2. 每道题的 introductie 和 answer 是分开的：
   - introductie 是题目开头的背景介绍（通常包含情境、公式、图表说明等）
   - answer 是 correctievoorschrift 中的答案内容

3. 数学公式处理：
   - 行内公式用 \(...\) 包裹
   - 独立公式用 \[...\] 包裹
   - 保留所有数学符号和运算

4. 换行处理：
   - 保留原文的换行结构
   - 列表项用 \n• 开头
   - 多个段落用 \n\n 分隔

5. 如果题目没有 introductie，则 "introductie": ""
   - 如果题目没有答案，则 "answer": ""

## 输出格式

只输出 JSON 数组，不要添加任何额外文字。

[
  {
    "id": "Vraag 1",
    "score": "maximumscore 3",
    "introductie": "背景介绍文字...\n\n可能包含公式 \( E = mc^2 \)...",
    "answer": "• 答案要点1\n• 答案要点2"
  }
]

## PDF 内容

[在这里粘贴 PDF 提取的文字]
'''


import sys
import io
import json
import argparse
import os
import re
from playwright.sync_api import sync_playwright

# 强制使用UTF-8编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加命令行参数解析
parser = argparse.ArgumentParser()
parser.add_argument('--json', default=None, help='JSON文件路径（可选；不提供时仅执行筛选和点击 AI 按钮）')
parser.add_argument('--vak', default='Wiskunde C', help='科目')
parser.add_argument('--niveau', default='vwo', help='级别')
parser.add_argument('--jaar', default='2023', help='年份')
parser.add_argument('--tijdvak', default='2', help='时间段')
args = parser.parse_args()

# 使用传入的JSON文件（可选）
answers = []
json_path = None
if args.json:
    json_path = os.path.abspath(args.json)
    with open(json_path, 'r', encoding='utf-8') as f:
        answers = json.load(f)

# 然后使用 args.vak, args.niveau, args.jaar, args.tijdvak
# 替代原来硬编码的值

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    # ========== 1. 登录 ==========
    print("🔐 正在登录...")
    page.goto("https://jamp-amber.vercel.app")
    page.wait_for_timeout(2000)
    page.fill("#email", "examenvragen@johandewittscholengroep.nl")
    page.fill("#password", "dqRH8@%kLNR9")
    page.click("button.bg-emerald-600")
    page.wait_for_timeout(3000)
    print("✅ 登录成功")
    
    # ========== 2. 导航到 examenvragen ==========
    print("📂 导航到 examenvragen...")
    page.goto("https://jamp-amber.vercel.app/dashboard/admin/examenvragen")
    page.wait_for_timeout(3000)
    
    # ========== 3. 选择筛选条件（使用传入的参数） ==========
    print("📋 选择筛选条件...")
    selects = page.query_selector_all("select")
    selects[0].select_option(args.vak)      # 使用参数
    selects[1].select_option(args.niveau)   # 使用参数
    selects[2].select_option(args.jaar)     # 使用参数
    selects[3].select_option(args.tijdvak)  # 使用参数
    page.wait_for_timeout(500)
    
    print("🔘 点击 Toepassen...")
    page.click("button.bg-accent-orange")
    page.wait_for_timeout(3000)
    print("✅ 筛选已应用")
    
    rows = page.query_selector_all("tr.cursor-pointer")
    total_questions = len(rows)
    print(f"📝 找到 {total_questions} 道题")
    
    # ============================================================
    # 辅助函数：填入答案（正确触发框架更新）
    # ============================================================
    def fill_answer(page, answer_text):
        """填入答案（正确触发框架更新）"""
        
        # 情况1：已经是 textarea（空答案框）
        textarea = page.query_selector("textarea[placeholder='(geen antwoord / correctievoorschrift)']")
        if textarea:
            print(f"  ✅ 找到 textarea（空答案框）")
            # 清空并填入
            textarea.fill("")
            textarea.fill(answer_text)
            # 触发 input 事件（框架需要）
            page.evaluate("element => element.dispatchEvent(new Event('input', { bubbles: true }))", textarea)
            print(f"  ✅ 已填入答案 (长度: {len(answer_text)} 字符)")
            return True
        
        # 情况2：已有答案的 div（绿色边框）
        answer_div = page.query_selector("div.border-green-200 div[title='Klik om te bewerken']")
        if answer_div:
            print(f"  🖱️ 找到已有答案的 div，点击激活编辑模式...")
            # 点击 div 激活编辑（会变成 textarea）
            answer_div.click()
            page.wait_for_timeout(500)
            
            # 等待 textarea 出现
            textarea = page.query_selector("textarea[placeholder='(geen antwoord / correctievoorschrift)']")
            if textarea:
                print(f"  ✅ 已激活 textarea")
                # 清空并填入
                textarea.fill("")
                textarea.fill(answer_text)
                page.evaluate("element => element.dispatchEvent(new Event('input', { bubbles: true }))", textarea)
                print(f"  ✅ 已填入答案 (长度: {len(answer_text)} 字符)")
                return True
            else:
                # 如果点击后没有变成 textarea，尝试双击或点击内部的 span
                print(f"  ⚠️ 点击后未出现 textarea，尝试双击...")
                answer_div.dblclick()
                page.wait_for_timeout(500)
                textarea = page.query_selector("textarea[placeholder='(geen antwoord / correctievoorschrift)']")
                if textarea:
                    textarea.fill("")
                    textarea.fill(answer_text)
                    page.evaluate("element => element.dispatchEvent(new Event('input', { bubbles: true }))", textarea)
                    print(f"  ✅ 已填入答案 (长度: {len(answer_text)} 字符)")
                    return True
                else:
                    # 实在不行，用 JavaScript 触发框架更新（使用 React 的合成事件）
                    print(f"  🔧 尝试通过 JavaScript 触发 React 事件...")
                    page.evaluate("""
                        (text) => {
                            const div = document.querySelector('div.border-green-200 div[title="Klik om te bewerken"]');
                            if (div) {
                                // 触发 React 的 onChange 事件
                                const event = new Event('input', { bubbles: true });
                                // 设置 textContent 但不直接修改 innerHTML
                                const span = div.querySelector('span');
                                if (span) {
                                    span.textContent = text;
                                }
                                div.dispatchEvent(event);
                                // 也触发一个 change 事件
                                div.dispatchEvent(new Event('change', { bubbles: true }));
                            }
                        }
                    """, answer_text)
                    print(f"  ✅ 已尝试通过 JS 更新内容 (长度: {len(answer_text)} 字符)")
                    return True
        
        print(f"  ❌ 找不到答案区域")
        return False
    

    def fill_introductie(page, introductie_text):
      """填入 introductietekst（自动处理空框和已有内容）"""
      
      # 情况1：空的 introductie textarea
      textarea = page.query_selector("textarea[placeholder='(geen introductietekst)']")
      if textarea:
          print(f"  ✅ 找到空的 introductie textarea")
          textarea.fill("")
          textarea.fill(introductie_text)
          page.evaluate("element => element.dispatchEvent(new Event('input', { bubbles: true }))", textarea)
          print(f"  ✅ 已填入 introductie (长度: {len(introductie_text)} 字符)")
          return True
      
      # 情况2：已有 introductie 的 div（有内容的）
      # 通常 introductie 的 div 没有绿色边框，需要找特定的结构
      intro_div = page.query_selector("div.flex-1.flex-col.rounded-xl.p-4:not(.border-green-200) div[title='Klik om te bewerken']")
      if not intro_div:
          # 尝试更通用的选择器
          intro_div = page.query_selector("div[title='Klik om te bewerken']:not(div.border-green-200 div[title='Klik om te bewerken'])")
      
      if intro_div:
          print(f"  🖱️ 找到已有 introductie 的 div，点击激活...")
          intro_div.click()
          page.wait_for_timeout(500)
          
          # 检查是否变成了 textarea
          textarea = page.query_selector("textarea[placeholder='(geen introductietekst)']")
          if textarea:
              print(f"  ✅ 已激活 introductie textarea")
              textarea.fill("")
              textarea.fill(introductie_text)
              page.evaluate("element => element.dispatchEvent(new Event('input', { bubbles: true }))", textarea)
              print(f"  ✅ 已填入 introductie (长度: {len(introductie_text)} 字符)")
              return True
          else:
              # 用 JavaScript 直接修改
              print(f"  📝 直接用 JavaScript 修改 introductie div 内容...")
              page.evaluate("""
                  (text) => {
                      const div = document.querySelector('div[title="Klik om te bewerken"]:not(div.border-green-200 div[title="Klik om te bewerken"])');
                      if (div) {
                          const span = div.querySelector('span');
                          if (span) {
                              span.textContent = text;
                          }
                          div.dispatchEvent(new Event('input', { bubbles: true }));
                      }
                  }
              """, introductie_text)
              print(f"  ✅ 已填入 introductie (长度: {len(introductie_text)} 字符)")
              return True
      
      # 情况3：完全找不到 introductie 框
      print(f"  ⚠️ 找不到 introductie 框，跳过")
      return False


    def fill_vraag(page, vraag_text):
      """填入题目本身的 vraag tekst"""

      textarea = page.query_selector("textarea[placeholder='(geen vraagtekst)']")
      if textarea:
          print(f"  ✅ 找到 vraag textarea")
          textarea.fill("")
          textarea.fill(vraag_text)
          page.evaluate("element => element.dispatchEvent(new Event('input', { bubbles: true }))", textarea)
          print(f"  ✅ 已填入 vraag (长度: {len(vraag_text)} 字符)")
          return True

      print(f"  ⚠️ 找不到 vraag 框，跳过")
      return False


    def fill_score(page, score_text):
      """填入分数输入框"""

      if not score_text:
          return False

      match = re.search(r"(\d+)", str(score_text))
      if not match:
          print(f"  ⚠️ 无法从 score 提取数字: {score_text}")
          return False

      score_value = match.group(1)
      score_input = page.query_selector("input[type='number'][min='0']")
      if score_input:
          print(f"  ✅ 找到 score 输入框")
          score_input.fill(score_value)
          page.evaluate("element => element.dispatchEvent(new Event('input', { bubbles: true }))", score_input)
          print(f"  ✅ 已填入 score: {score_value}")
          return True

      print(f"  ⚠️ 找不到 score 输入框，跳过")
      return False


    def click_ai_suggestions(page):
      """点击题目编辑页里的 AI-suggesties 按钮"""

      selectors = [
          "button[title='AI-suggesties voor vaktaal én schooltaal, op basis van de introtekst en de vraag']",
          "button:has-text('AI')",
          "button[aria-label*='AI']",
      ]

      for selector in selectors:
          try:
              button = page.query_selector(selector)
              if button:
                  print(f"  ✨ 找到 AI 按钮，点击中 ({selector})...")
                  button.click()
                  page.wait_for_timeout(1000)
                  print("  ✅ 已点击 AI 按钮")
                  return True
          except Exception as e:
              print(f"  ⚠️ 点击 AI 按钮失败 ({selector}): {e}")

      print("  ⚠️ 找不到 AI 按钮，跳过")
      return False
    
    # ============================================================
    # 辅助函数：关闭模态框（安全版）
    # ============================================================
    def close_modal(page):
        try:
            modal = page.query_selector("[role='dialog']")
            if not modal:
                return False
            
            print("  🔔 检测到模态框，尝试关闭...")
            
            close_btn = page.query_selector("button:has-text('Annuleren')") or \
                       page.query_selector("button:has-text('Sluiten')") or \
                       page.query_selector("button:has-text('Close')") or \
                       page.query_selector("button:has-text('OK')") or \
                       page.query_selector("button:has-text('Ja')") or \
                       page.query_selector("button:has-text('Doorgaan')")
            
            if close_btn:
                close_btn.click()
                page.wait_for_timeout(500)
                try:
                    page.wait_for_selector("[role='dialog']", state="detached", timeout=5000)
                except:
                    pass
                print("  ✅ 模态框已关闭 (按钮)")
                return True
            
            page.keyboard.press("Escape")
            page.wait_for_timeout(500)
            
            if not page.query_selector("[role='dialog']"):
                print("  ✅ 模态框已关闭 (Escape)")
                return True
            
            modal = page.query_selector("[role='dialog']")
            if modal:
                box = modal.bounding_box()
                if box:
                    page.mouse.click(box['x'] - 50, box['y'] - 50)
                    page.wait_for_timeout(500)
                    print("  ✅ 模态框已关闭 (点击外部)")
                    return True
            
            return False
        except Exception as e:
            print(f"  ⚠️ 关闭模态框时出错: {e}")
            try:
                page.keyboard.press("Escape")
            except:
                pass
            return False

    if not answers:
        print("✨ 未提供 JSON，进入仅点击 AI 按钮模式")
        for i in range(total_questions):
            print(f"\n{'='*50}")
            print(f"📌 [{i+1}/{total_questions}] 打开题目并点击 AI 按钮...")

            close_modal(page)

            rows = page.query_selector_all("tr.cursor-pointer")
            if i >= len(rows):
                print(f"  ⚠️ 行数不足")
                break

            row = rows[i]
            row.click()
            page.wait_for_timeout(2000)

            click_ai_suggestions(page)

            save_btn = page.query_selector("button:has-text('Opslaan en volgende vraag')")
            if save_btn:
                print(f"  💾 点击保存并进入下一题...")
                save_btn.click()
                page.wait_for_timeout(1500)
                close_modal(page)
                page.wait_for_timeout(1000)
            else:
                print(f"  ⚠️ 找不到保存按钮，尝试关闭当前页并继续")
                close_modal(page)

        print(f"\n✅ 仅点击 AI 按钮的流程完成！")
        input("按 Enter 关闭浏览器...")
        browser.close()
        sys.exit(0)
    
# ========== 主循环 ==========
    for i in range(total_questions):
        print(f"\n{'='*50}")
        print(f"📌 [{i+1}/{total_questions}] 开始处理...")
        
        close_modal(page)
        
        rows = page.query_selector_all("tr.cursor-pointer")
        if i >= len(rows):
            print(f"  ⚠️ 行数不足")
            break
        row = rows[i]
        
        number_cell = row.query_selector("td:first-child")
        question_number = number_cell.inner_text().strip() if number_cell else str(i+1)
        print(f"  题号: Vraag {question_number}")
        
        # ===== 查找当前题目的数据 =====
        vraag_text = ""
        introductie_text = ""
        answer_text = ""
        score_text = ""
        for a in answers:
            if a["id"] == f"Vraag {question_number}":
                vraag_text = a.get("vraag", "")
                introductie_text = a.get("introductie", "")
                answer_text = a.get("answer", "")
                score_text = a.get("score", "")
                break
        
        if not answer_text and not introductie_text and not vraag_text and not score_text:
            print(f"  ⚠️ 无可填内容，跳过")
            row.click()
            page.wait_for_timeout(1500)
            save_btn = page.query_selector("button:has-text('Opslaan en volgende vraag')")
            if save_btn:
                save_btn.click()
                page.wait_for_timeout(1500)
                close_modal(page)
            continue
        
        print(f"  🖱️ 点击行进入编辑...")
        row.click()
        page.wait_for_timeout(2000)

        # ===== 填入 vraag =====
        if vraag_text:
            print(f"  📝 正在填入 vraag...")
            if not fill_vraag(page, vraag_text):
                print(f"  ⚠️ vraag 填入失败，继续...")
        else:
            print(f"  ℹ️ 没有 vraag 需要填入")
        
        # ===== 填入 introductie =====
        if introductie_text:
            print(f"  📝 正在填入 introductie...")
            if not fill_introductie(page, introductie_text):
                print(f"  ⚠️ introductie 填入失败，继续...")
        else:
            print(f"  ℹ️ 没有 introductie 需要填入")

        # ===== 填入 score =====
        if score_text:
            print(f"  🧮 正在填入 score...")
            if not fill_score(page, score_text):
                print(f"  ⚠️ score 填入失败，继续...")
        else:
            print(f"  ℹ️ 没有 score 需要填入")

        # ===== 点击 AI 建议按钮 =====
        print(f"  ✨ 尝试点击 AI 建议按钮...")
        click_ai_suggestions(page)
        
        # ===== 填入答案 =====
        if answer_text:
            if not fill_answer(page, answer_text):
                print(f"  ❌ 填入答案失败，跳过")
                save_btn = page.query_selector("button:has-text('Opslaan en volgende vraag')")
                if save_btn:
                    save_btn.click()
                    page.wait_for_timeout(1500)
                    close_modal(page)
                continue
        else:
            print(f"  ℹ️ 没有答案需要填入")
        
        # ===== 点击保存 =====
        save_btn = page.query_selector("button:has-text('Opslaan en volgende vraag')")
        if not save_btn:
            save_btn = page.query_selector("button[title='Wijzigingen opslaan en naar de volgende vraag']")
        
        if save_btn:
            print(f"  💾 点击保存按钮...")
            save_btn.click()
            print(f"  ✅ 已点击保存")
            page.wait_for_timeout(1500)
            close_modal(page)
            page.wait_for_timeout(1000)
            
            try:
                page.wait_for_selector("tr.cursor-pointer", timeout=10000)
                print(f"  📄 下一题已加载")
            except:
                print(f"  ⚠️ 等待列表超时，尝试继续...")
                if page.query_selector("button:has-text('Opslaan en volgende vraag')"):
                    print(f"  🔄 仍在编辑页面，尝试再次点击保存...")
                    save_btn = page.query_selector("button:has-text('Opslaan en volgende vraag')")
                    if save_btn:
                        save_btn.click()
                        page.wait_for_timeout(2000)
        else:
            print(f"  ❌ 找不到保存按钮")
            break
    
    print(f"\n✅ 所有题目处理完成！")
    input("按 Enter 关闭浏览器...")
    browser.close()