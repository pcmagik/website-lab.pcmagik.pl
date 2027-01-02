"""Crawler discovery files: sitemap, robots.txt, llms.txt, IndexNow key and their packaging."""
import re
import subprocess
import unittest
from pathlib import Path
import test_publication

ROOT = Path(__file__).resolve().parents[1]


class SitemapTest(unittest.TestCase):
    setUp = test_publication.PublicationTest.setUp
    episode = test_publication.PublicationTest.episode
    evidence = test_publication.PublicationTest.evidence
    publish = test_publication.PublicationTest.publish

    def test_sitemap_lists_every_generated_page_and_ships_with_root_text_files(self):
        self.feed['episodes'] = [self.episode('pixel', 19)]
        for name in ['CNAME', '.nojekyll', 'README.md', 'LICENSE', 'robots.txt', 'llms.txt', 'abc123.txt']:
            (self.root/name).write_text('fixture')
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        urls = re.findall(r'<loc>(.*?)</loc>', (self.root/'sitemap.xml').read_text())
        self.assertEqual(sorted(urls), sorted('https://lab.pcmagik.pl' + p for p in
                         ['/', '/episodes/', '/episodes/pixel/', '/privacy/', '/ranking/']))
        out = self.root/'.tmp/public'
        result = subprocess.run(['python3', str(self.root/'bin/package_site.py'), str(out)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ['sitemap.xml', 'robots.txt', 'llms.txt', 'abc123.txt']:
            self.assertTrue((out/name).is_file(), name)


class RobotsTest(unittest.TestCase):
    def test_robots_allows_every_crawler_and_points_to_sitemap(self):
        robots = (ROOT/'robots.txt').read_text()
        self.assertNotIn('Disallow', robots)
        for agent in ['*', 'GPTBot', 'ClaudeBot', 'PerplexityBot', 'Google-Extended', 'CCBot']:
            self.assertIn(f'User-agent: {agent}\n', robots)
        self.assertEqual(robots.count('Content-Signal: search=yes, ai-input=yes, ai-train=yes'), 2)
        self.assertIn('Sitemap: https://lab.pcmagik.pl/sitemap.xml', robots)


if __name__ == '__main__':
    unittest.main()
