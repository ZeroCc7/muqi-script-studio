from __future__ import annotations

import unittest

from server import build_storyboard_prompt, build_storyboard_prompt_preview_messages


class StoryboardPromptTests(unittest.TestCase):
    def test_prompt_locks_uploaded_character_reference_and_includes_story(self):
        prompt = build_storyboard_prompt(
            ep_num=3,
            title="雨夜重逢",
            goal="主角发现旧敌线索",
            conflict="追兵逼近，角色必须隐藏身份",
            hook="她说出前世暗号",
            script_content="角色在雨夜巷口停下，镜头推近她的眼神。",
            worldbuilding="近未来东方都市，霓虹雨夜。",
            characters="林晚，女主，黑色长发，银色风衣。",
            project_title="幕启测试项目",
            work_type="短剧",
            video_duration="12秒",
            shot_count="6个关键镜头",
            style="电影级冷色写实",
            mood="紧张、克制",
            color_scheme="蓝黑、银白",
            environment="雨夜巷口、霓虹灯、湿润石板路",
            special_requirements="保留伞作为关键道具",
            character_reference_image_url="/uploads/p1/char.webp",
        )

        self.assertIn("上传角色设定图作为参考图", prompt)
        self.assertIn("严格以我上传的角色设定图作为唯一角色参考标准", prompt)
        self.assertIn("Reference Character Lock: Enabled", prompt)
        self.assertIn("项目名称：\n【幕启测试项目】", prompt)
        self.assertIn("视频时长：\n【12秒】", prompt)
        self.assertIn("镜头数量：\n【6个关键镜头】", prompt)
        self.assertIn("【完整剧情描述】", prompt)
        self.assertIn("第3集《雨夜重逢》", prompt)
        self.assertIn("保留伞作为关键道具", prompt)
        self.assertIn("low quality, blurry, distorted face", prompt)

    def test_prompt_includes_multiple_character_reference_images(self):
        prompt = build_storyboard_prompt(
            ep_num=1,
            title="Test",
            character_reference_image_urls=[
                "/uploads/p1/hero-front.webp",
                "/uploads/p1/hero-side.webp",
            ],
        )

        self.assertIn("/uploads/p1/hero-front.webp", prompt)
        self.assertIn("/uploads/p1/hero-side.webp", prompt)

    def test_prompt_preview_messages_include_reference_identity_labels(self):
        messages = build_storyboard_prompt_preview_messages(
            base_prompt="BASE PROMPT",
            character_references=[
                {"name": "Lin Wan", "url": "/uploads/p1/hero-front.webp"},
                {"name": "Young Lin Wan", "url": "/uploads/p1/hero-child.webp"},
            ],
        )
        joined = "\n".join(item["content"] for item in messages)

        self.assertIn("BASE PROMPT", joined)
        self.assertIn("Lin Wan", joined)
        self.assertIn("/uploads/p1/hero-front.webp", joined)
        self.assertIn("Young Lin Wan", joined)
        self.assertIn("/uploads/p1/hero-child.webp", joined)
        self.assertIn("final image generation prompt", joined)


if __name__ == "__main__":
    unittest.main()
