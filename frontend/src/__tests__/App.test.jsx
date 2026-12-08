import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import App from '../App';

describe('Avengers Hospital Frontend', () => {
  beforeEach(() => {
    global.fetch = vi.fn((url) => {
      if (String(url).includes('/api/hospital')) {
        return Promise.resolve({
          ok: true,
          json: () =>
            Promise.resolve({
              hospital: {
                sample_data_notice: 'SAMPLE DATA – NOT VERIFIED REAL HOSPITAL INFORMATION.',
                contacts: {
                  general_reception: '+91-000-555-0100 (SAMPLE DEMO)',
                  appointment_desk: '+91-000-555-0110 (SAMPLE DEMO)',
                  pharmacy_desk: '+91-000-555-0120 (SAMPLE DEMO)',
                  emergency_desk: '+91-000-555-0199 (SAMPLE DEMO)',
                },
                visiting_hours: { outpatient_hours: 'Mon-Sat 8:00 AM - 8:00 PM' },
                location: { address: '42 Stark Medical Avenue', address_ta: '42 ஸ்டார்க் சாலை' },
                emergency_instructions: {
                  warning_en: 'Emergency alert test',
                  warning_ta: 'அவசர எச்சரிக்கை',
                  action_steps: ['Call local emergency services immediately.'],
                },
                facilities: ['24/7 Pharmacy'],
                announcements: [{ id: 'A1', title: 'Demo Notice', title_ta: 'மாதிரி', summary: 'Active' }],
              },
              faqs: [],
            }),
        });
      }
      if (String(url).includes('/api/departments')) {
        return Promise.resolve({
          ok: true,
          json: () =>
            Promise.resolve({
              departments: [
                {
                  id: 'cardiology',
                  name: 'Cardiology',
                  name_ta: 'இதயவியல்',
                  floor: '2nd Floor',
                  floor_ta: '2-வது தளம்',
                  head_doctor: 'Dr. Aarav Stark',
                  timings: '9 AM - 5 PM',
                  description: 'Heart care',
                  description_ta: 'இதய பராமரிப்பு',
                  services: ['ECG'],
                },
              ],
            }),
        });
      }
      if (String(url).includes('/api/doctors')) {
        return Promise.resolve({
          ok: true,
          json: () =>
            Promise.resolve({
              doctors: [
                {
                  id: 'DOC001',
                  name: 'Dr. Aarav Stark',
                  name_ta: 'டாக்டர் ஆரவ் ஸ்டார்க்',
                  department_id: 'cardiology',
                  department: 'Cardiology',
                  specialty: 'Preventive Cardiology',
                  specialty_ta: 'இதயவியல்',
                  qualification: 'DM',
                  experience_years: 14,
                  languages: ['English', 'Tamil'],
                  consultation_days: ['Monday'],
                  consultation_timings: '9:00 AM - 5:00 PM',
                  room: 'Room 204',
                  demo_availability_status: 'Available Today (Demo Status)',
                },
              ],
            }),
        });
      }
      return Promise.resolve({ ok: true, json: () => Promise.resolve({}) });
    });
  });

  it('renders hero heading, tagline, and dual portal CTAs', async () => {
    render(<App />);
    expect(
      await screen.findByRole('heading', { name: /Protecting Health\. Serving Humanity\./i })
    ).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: /Patient Assistance/i }).length).toBeGreaterThanOrEqual(2);
    expect(screen.getAllByRole('button', { name: /Doctor Portal/i }).length).toBeGreaterThanOrEqual(2);
  });

  it('switches language to Tamil and back to English', async () => {
    render(<App />);
    const langSelect = await screen.findByLabelText(/Language/i);
    fireEvent.change(langSelect, { target: { value: 'ta' } });
    expect(screen.getByText(/அவெஞ்சர்ஸ் மருத்துவமனைக்கு நல்வரவு/i)).toBeInTheDocument();
    fireEvent.change(langSelect, { target: { value: 'en' } });
    expect(screen.getByText(/Welcome to Avengers Hospital/i)).toBeInTheDocument();
  });

  it('opens Accessibility Panel and toggles High Contrast mode', async () => {
    render(<App />);
    fireEvent.click(await screen.findByRole('button', { name: /Accessibility/i }));
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    const contrastSwitch = screen.getByRole('switch', { name: /High Contrast Mode/i });
    fireEvent.click(contrastSwitch);
    expect(contrastSwitch).toHaveAttribute('aria-checked', 'true');
  });

  it('opens Avengers Health Assistant chatbot with welcome message and suggested questions', async () => {
    render(<App />);
    const launchers = await screen.findAllByRole('button', { name: /Open Avengers Health Assistant/i });
    fireEvent.click(launchers[0]);
    await waitFor(() => {
      expect(
        screen.getByText(/Hello! Welcome to Avengers Hospital\. I'm your AI hospital assistant\./i)
      ).toBeInTheDocument();
    });
    expect(screen.getByRole('button', { name: /Which doctors are available today\?/i })).toBeInTheDocument();
  });

  it('navigates to Doctor Portal login interface', async () => {
    render(<App />);
    const doctorBtns = await screen.findAllByRole('button', { name: /Doctor Portal/i });
    fireEvent.click(doctorBtns[0]);
    expect(screen.getByRole('heading', { name: /Doctor Portal \(Demonstration\)/i })).toBeInTheDocument();
  });

  it('navigates Patient Dashboard tabs and displays doctors & departments', async () => {
    render(<App />);
    const patientBtns = await screen.findAllByRole('button', { name: /Patient Assistance/i });
    fireEvent.click(patientBtns[0]);
    expect(await screen.findByText(/Dr\. Aarav Stark/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /^Departments$/i }));
    expect(await screen.findByText(/2nd Floor/i)).toBeInTheDocument();
  });
});
