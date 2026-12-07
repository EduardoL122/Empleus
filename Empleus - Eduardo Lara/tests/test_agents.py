import unittest

from agents.profile_analyzer import ProfileAnalyzerAgent
from agents.talent_matcher import TalentMatchingAgent


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.candidate = {
            'id': 1,
            'name': 'Camila Rojas',
            'email': 'camila@example.com',
            'skills': 'Python, SQL, Flask, Git',
        }
        self.offer = {
            'id': 1,
            'title': 'Desarrollador Python Junior',
            'company': 'NubeLab',
            'skills': 'Python, Flask, SQL, Git',
        }

    def test_profile_analyzer_detects_skills_and_matching_offer(self):
        result = ProfileAnalyzerAgent().analyze(self.candidate, [self.offer])
        self.assertIn('python', result['skills'])
        self.assertEqual(result['best_offers'][0]['score'], 100)

    def test_talent_matcher_returns_explanation_and_score(self):
        result = TalentMatchingAgent().match(self.offer, [self.candidate])
        self.assertEqual(result[0]['score'], 100)
        self.assertEqual(result[0]['level'], 'Alta compatibilidad')
        self.assertEqual(result[0]['missing'], [])


if __name__ == '__main__':
    unittest.main()
