import { render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import App from './app';

describe('Accountable workspace', () => {
  beforeEach(() => {
    const payloads: Record<string, unknown> = {
      '/api/organizations': [], '/api/contacts': [], '/api/deals': [],
      '/api/dashboard': { open_value: 0, weighted_value: 0, open_count: 0, stages: [], won_by_month: [], activities: [], follow_ups: [] },
    };
    vi.stubGlobal('fetch', vi.fn(async (input: RequestInfo | URL) => new Response(JSON.stringify(payloads[String(input)]), { status: 200, headers: { 'Content-Type': 'application/json' } })));
  });

  it('shows primary navigation and dashboard heading', async () => {
    render(<App />);
    expect(screen.getByRole('navigation', { name: 'Primary navigation' })).toBeInTheDocument();
    expect(await screen.findByRole('heading', { name: 'Your sales, in view.' })).toBeInTheDocument();
  });
});
