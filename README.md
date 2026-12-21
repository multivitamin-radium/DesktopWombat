# 袋熊大王 · Windows 桌宠

![袋熊大王](poses.png)

一只会趴在屏幕边缘打盹的 Windows 桌宠。摸摸它、逗它玩，或从桌面打开你自己的 ChatGPT Dot 对话。

**[下载 Windows x64 独立版 DesktopWombat.exe](https://github.com/multivitamin-radium/DesktopWombat/releases/latest/download/DesktopWombat.exe)** · [所有版本](https://github.com/multivitamin-radium/DesktopWombat/releases)

## 第一次使用

1. 在 Releases 的 Assets 中下载 DesktopWombat.exe，放在你希望长期保存的文件夹，双击运行。独立版自带 Python 和动画素材，首次启动需要几秒钟。程序目前没有数字签名。
2. 在屏幕边缘找到抓着边框的小袋熊。若正在全屏游戏或播放视频，请先退出全屏。将鼠标停在袋熊身上片刻即可展开。
3. 可以直接摸头、轻扫屁股或按住身体拖动。右键可退出、切换语言、关闭叫声或管理开机启动。更新前请先右键退出旧版。
4. 只玩桌宠无需登录。使用助手需要能访问 ChatGPT Dots 的账号。请先在 Microsoft Edge 登录自己的账号。

## 接入自己的 Dot

1. 用 Edge 打开 [ChatGPT Dots](https://chatgpt.com/dots)，选择要连接的助手，进入具体对话。
2. 按 Ctrl+L、Ctrl+C 复制地址栏的完整网址。格式示例为 `https://chatgpt.com/dots/example_123~abc`。请使用实际对话地址，首页、分享链接和带查询参数的网址无法绑定。
3. 右键袋熊，选择 **更换 Dot 对话链接…**，粘贴并保存。先点左侧对话气泡，确认打开的是自己的对话。清空网址并保存可解除绑定。
4. 要语音交谈，点击 **呼叫大王**，保持 Edge 小窗在前台，按网页提示授权麦克风。自动拨号要求网页标题为「袋熊大王」且网址与绑定值匹配。其他名称或等待约 12 秒仍未接通时，核对对话后手动点网页电话图标。
5. 看到通话状态后再说出任务。助手能力和可访问的数据由你的 Dot 与已授权服务决定。请在网页中完成任务确认、静音或挂断。

下载包不包含作者的助手配置、私人链接或聊天记录。绑定信息按 Windows 用户保存。请勿在 Issue 中粘贴真实对话链接。

程序用 Edge 的应用窗口模式打开官方对话。DotWindow.exe 使用 Windows UI Automation，只在新出现的前台 Edge 窗口中核对页面标题「袋熊大王」及绑定网址，通过后调整大小并置顶。只有点击呼叫才查找唯一可用的发起通话按钮并尝试操作一次。打开文字对话不会拨号。切换前台窗口、网页改版、按钮语言不匹配、登录失效、系统拦截辅助程序等都可能需要手动操作。没有 Edge 时尝试默认浏览器。关闭小窗可解除该窗口的置顶。

桌宠没有内嵌 Dot SDK，也不提供后台语音唤醒。它不直接采集音频、读取账号凭据或同步对话历史。麦克风和任务权限由 ChatGPT 与浏览器管理。绑定网址保存在当前用户的 %LOCALAPPDATA%\WombatKing\dot.json 中，勿将此文件分享给他人。分发包不含个人链接和模拟语音。

## 陪它玩

- 休息时双爪抓住屏幕边缘，左右镜像显示。当前屏幕的前台应用进入全屏，袋熊会隐藏，退出全屏后回到贴边休息。休息图为 68 × 93 像素，展开为 234 × 205 像素。
- 在右侧圆臀上点一下，或不按键来回轻扫。第一次会撑住前爪、抬后腿挠臀侧，第二次会靠着树桩蹭屁股，之后轮换。静止悬停不会触发动作。
- 摸头会轮换贴贴、偷看、蹦跳和犯困。按住身体拖动可以换边。鼠标移开后默认 3 秒收起。右键可立即收起。悬停展开时保留原窗口的键盘焦点，点过袋熊后可按 Esc。
- 下排依次打开日历、定时任务和 Gmail。点设置 →「切换到 English」可切换桌宠界面语言，选「Switch to 中文」切回。偏好按 Windows 用户保存，不改变 ChatGPT 网页的语言。设置里还可管理登录自启和选择收起延时（1、3 或 6 秒）。右键菜单还提供更换对话链接和退出功能。开机自启默认关闭。
- Hover over the mascot to expand. Stroke the head or rump. Choose Settings → Switch to 中文 to return to Chinese. **Call Dot** attempts a real voice call in Edge. The chat bubble opens the conversation without calling.

## 从源码运行和打包

在 Windows x64 安装 Python 3.12（含 Tcl/Tk），下载完整源码后双击 Start-Wombat.cmd。直接运行源码无需安装构建依赖。使用以下命令生成独立程序，输出位于 dist/DesktopWombat.exe。构建机需要 .NET Framework 4.x 的 C# 编译器。

```powershell
python -m pip install pyinstaller==6.22.3
.\Build-EXE.cmd
```

## 测试和重建



- 双击 Run-Test.cmd 运行回归测试。命令 python preview.py 会打开两段本地动画并检查帧数、半透明边缘和透明区点击穿透。先退出已运行的桌宠，运行 python preview.py --fullscreen 还会用短暂的全屏窗口检查自动隐藏和恢复。测试不会拨号。
- 使用 python -c "import voice; print(voice.open_dot(voice.load(),check=True))" 可在已绑定的 Windows 用户下检查真实网页。返回 ready 表示找到可操作按钮，检测不会拨号，不代表通话已建立。
- 如需改绘，先退出运行中的桌宠以释放素材文件。安装 Pillow 和 resvg-py 0.5.0，在有微软雅黑的 Windows 上运行 python build_art.py。动画曲线与矢量路径在 animation.py，菜单布局在 layout.py。动作按 50 帧/秒制作，呼吸按 24 帧/秒制作。实际显示速度受机器负载影响。
- 双击 Build-DotWindow.cmd 使用系统 .NET Framework 4.x 的 C# 编译器从 DotWindow.cs 重建辅助程序。没有该程序时只能手动发起通话。

## 设计与接入参考

- [ChatGPT 官方 Dot 通话说明](https://learn.chatgpt.com/docs/dots/channels)介绍了网页端电话按钮和同一个 Dot 的联系渠道。桌宠的自动操作依赖网页当前界面。
- [Kando](https://github.com/kando-menu/kando) 的径向布局和 [VPet](https://github.com/LorisYounger/VPet) 的桌宠动作分类为交互提供参考。
- [裸鼻袋熊](https://australian.museum/learn/animals/mammals/bare-nosed-wombat/)的体形特征与用户提供的两张图片、五段动图共同用于观察比例和动作。角色、配件、树桩和图标均用原创路径绘制，便携包不含参考原件。

点击展开的袋熊会播放原创短鸣，可在设置中关闭。拖动和悬停无声。运行 python build_chirp.py 可重新生成 sounds/coo.wav。
## 授权

本仓库的原创代码、美术、动画、音效和文档采用 [MIT 许可证](LICENSE)，允许商用、修改和再分发。复制或分发本项目或其实质性部分时，请保留版权与许可声明。第三方组件遵循各自许可。

本项目由社区独立开发，与 OpenAI 无官方隶属关系。
