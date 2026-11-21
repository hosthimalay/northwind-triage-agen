"""Check the running assessment API with synthetic support tickets."""
import argparse

import httpx


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8000')
    parser.add_argument('--expect-generator', choices=(
        'deterministic_extract', 'openrouter_evidence_selection', 'openai_evidence_selection',
    ))
    args = parser.parse_args()
    with httpx.Client(base_url=args.url, timeout=90) as client:
        client.get('/health').raise_for_status()
        for channel in ('email', 'chat', 'docs_comment', 'forum'):
            response = client.post('/tickets', json={
                'ticket_id': f'REHEARSAL-{channel}', 'channel': channel,
                'subject': 'HTTP 429 API rate limit exceeded',
                'body': 'Requests exceed the rate limit. Please explain quota and backoff.',
            })
            response.raise_for_status()
            result = response.json()
            assert result['channel'] == channel, result['channel']
            assert all(0 <= result[f'{item}_confidence'] <= 1 for item in ('intent', 'urgency'))
            assert result['audit']['decision_id']
            if args.expect_generator:
                assert result['generator'] == args.expect_generator, result['reason']
                assert result['route'] == 'auto_respond' and result['citations']
            print(channel, result['route'], result['generator'], result['audit']['decision_id'])
        blocked = client.post('/tickets', json={
            'ticket_id': 'REHEARSAL-COMPROMISE', 'channel': 'email',
            'subject': 'Suspected compromise', 'body': 'Our production API key was stolen.',
        })
        blocked.raise_for_status()
        result = blocked.json()
        assert result['route'] == 'escalate' and 'compromise' in result['guardrails']
        assert result['answer'] is None and result['escalation_summary']
        print('compromise guardrail blocked the answer', result['audit']['decision_id'])
        invalid = client.post('/tickets', content='{', headers={'Content-Type': 'application/json'})
        assert invalid.status_code == 422, invalid.status_code
        client.get('/health').raise_for_status()


if __name__ == '__main__':
    main()
