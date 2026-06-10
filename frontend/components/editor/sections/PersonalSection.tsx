'use client';

import { useState, useEffect, useCallback } from 'react';
import type { ResumeSection, PersonalContent } from '../../../src/types/api';
import { useUpsertSection, useUpdateSection } from '../../../lib/hooks/useResume';
import { useAutoSave } from '../../../lib/hooks/useAutoSave';
import Input from '../../ui/Input';
import { SaveButton } from '../AutoSaveIndicator';

interface PersonalSectionProps {
  resumeId: string;
  section: ResumeSection | undefined;
}

// ── Country codes ──────────────────────────────────────────────

const COUNTRY_CODES = [
  { code: '+1',   label: '🇺🇸 +1',   name: 'US / Canada' },
  { code: '+44',  label: '🇬🇧 +44',  name: 'United Kingdom' },
  { code: '+91',  label: '🇮🇳 +91',  name: 'India' },
  { code: '+61',  label: '🇦🇺 +61',  name: 'Australia' },
  { code: '+49',  label: '🇩🇪 +49',  name: 'Germany' },
  { code: '+33',  label: '🇫🇷 +33',  name: 'France' },
  { code: '+39',  label: '🇮🇹 +39',  name: 'Italy' },
  { code: '+34',  label: '🇪🇸 +34',  name: 'Spain' },
  { code: '+31',  label: '🇳🇱 +31',  name: 'Netherlands' },
  { code: '+46',  label: '🇸🇪 +46',  name: 'Sweden' },
  { code: '+47',  label: '🇳🇴 +47',  name: 'Norway' },
  { code: '+45',  label: '🇩🇰 +45',  name: 'Denmark' },
  { code: '+41',  label: '🇨🇭 +41',  name: 'Switzerland' },
  { code: '+353', label: '🇮🇪 +353', name: 'Ireland' },
  { code: '+64',  label: '🇳🇿 +64',  name: 'New Zealand' },
  { code: '+65',  label: '🇸🇬 +65',  name: 'Singapore' },
  { code: '+81',  label: '🇯🇵 +81',  name: 'Japan' },
  { code: '+82',  label: '🇰🇷 +82',  name: 'South Korea' },
  { code: '+86',  label: '🇨🇳 +86',  name: 'China' },
  { code: '+60',  label: '🇲🇾 +60',  name: 'Malaysia' },
  { code: '+62',  label: '🇮🇩 +62',  name: 'Indonesia' },
  { code: '+66',  label: '🇹🇭 +66',  name: 'Thailand' },
  { code: '+63',  label: '🇵🇭 +63',  name: 'Philippines' },
  { code: '+84',  label: '🇻🇳 +84',  name: 'Vietnam' },
  { code: '+92',  label: '🇵🇰 +92',  name: 'Pakistan' },
  { code: '+880', label: '🇧🇩 +880', name: 'Bangladesh' },
  { code: '+55',  label: '🇧🇷 +55',  name: 'Brazil' },
  { code: '+52',  label: '🇲🇽 +52',  name: 'Mexico' },
  { code: '+7',   label: '🇷🇺 +7',   name: 'Russia' },
  { code: '+90',  label: '🇹🇷 +90',  name: 'Turkey' },
  { code: '+20',  label: '🇪🇬 +20',  name: 'Egypt' },
  { code: '+27',  label: '🇿🇦 +27',  name: 'South Africa' },
  { code: '+234', label: '🇳🇬 +234', name: 'Nigeria' },
  { code: '+971', label: '🇦🇪 +971', name: 'UAE' },
  { code: '+966', label: '🇸🇦 +966', name: 'Saudi Arabia' },
  { code: '+48',  label: '🇵🇱 +48',  name: 'Poland' },
];

/** Split a stored full name into first + last at the first space. */
function parseName(full: string): { firstName: string; lastName: string } {
  const trimmed = full.trim();
  const idx = trimmed.indexOf(' ');
  if (idx < 0) return { firstName: trimmed, lastName: '' };
  return { firstName: trimmed.slice(0, idx), lastName: trimmed.slice(idx + 1) };
}

/** Split a stored phone string like "+91 98765 43210" into code + number. */
function parsePhone(full: string): { countryCode: string; number: string } {
  if (!full) return { countryCode: '+1', number: '' };
  if (!full.startsWith('+')) return { countryCode: '+1', number: full };
  // Match longest code first to avoid "+1" swallowing "+1 800" from "+1 ..."
  const sorted = [...COUNTRY_CODES].sort((a, b) => b.code.length - a.code.length);
  for (const { code } of sorted) {
    if (full.startsWith(code)) {
      return { countryCode: code, number: full.slice(code.length).trim() };
    }
  }
  // Fallback: first token is the code
  const idx = full.indexOf(' ');
  if (idx > 0) return { countryCode: full.slice(0, idx), number: full.slice(idx + 1) };
  return { countryCode: '+1', number: full };
}

// ── Other fields (name is handled separately as first + last) ─

type OtherKey = Exclude<keyof PersonalContent, 'phone' | 'name'>;

const OTHER_FIELDS: { key: OtherKey; label: string; type?: string; placeholder: string }[] = [
  { key: 'email',     label: 'Email',      type: 'email', placeholder: 'jane@example.com' },
  { key: 'location',  label: 'Location',   placeholder: 'San Francisco, CA' },
  { key: 'linkedin',  label: 'LinkedIn',   type: 'url', placeholder: 'https://linkedin.com/in/janedoe' },
  { key: 'github',    label: 'GitHub',     type: 'url', placeholder: 'https://github.com/janedoe' },
  { key: 'portfolio', label: 'Portfolio',  type: 'url', placeholder: 'https://janedoe.dev' },
  { key: 'website',   label: 'Website',    type: 'url', placeholder: 'https://janedoe.com' },
];

// ── Component ─────────────────────────────────────────────────

export default function PersonalSection({ resumeId, section }: PersonalSectionProps) {
  const [form, setForm] = useState<PersonalContent>({
    name: '', email: '', phone: '', location: '',
    linkedin: '', github: '', portfolio: '', website: '',
  });
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [countryCode, setCountryCode] = useState('+1');
  const [phoneNumber, setPhoneNumber] = useState('');

  const upsert = useUpsertSection(resumeId);
  const update = useUpdateSection(resumeId);
  const { status, trigger, flush } = useAutoSave();

  // Initialise from saved section
  useEffect(() => {
    if (section?.content) {
      const c = section.content as unknown as PersonalContent;
      setForm({
        name:      c.name      ?? '',
        email:     c.email     ?? '',
        phone:     c.phone     ?? '',
        location:  c.location  ?? '',
        linkedin:  c.linkedin  ?? '',
        github:    c.github    ?? '',
        portfolio: c.portfolio ?? '',
        website:   c.website   ?? '',
      });
      const { firstName: fn, lastName: ln } = parseName(c.name ?? '');
      setFirstName(fn);
      setLastName(ln);
      const { countryCode: cc, number } = parsePhone(c.phone ?? '');
      setCountryCode(cc);
      setPhoneNumber(number);
    }
  }, [section]);

  const save = useCallback(
    async (data: PersonalContent) => {
      const content = data as unknown as Record<string, unknown>;
      if (section) {
        await update.mutateAsync({ sectionType: 'personal', data: { content } });
      } else {
        await upsert.mutateAsync({ section_type: 'personal', content });
      }
    },
    [section, update, upsert],
  );

  const handleNameChange = (first: string, last: string) => {
    const combined = [first, last].filter(Boolean).join(' ');
    const next = { ...form, name: combined };
    setForm(next);
    trigger(() => save(next));
  };

  const handleChange = (key: keyof PersonalContent, value: string) => {
    const next = { ...form, [key]: value };
    setForm(next);
    trigger(() => save(next));
  };

  const handleCountryCode = (code: string) => {
    setCountryCode(code);
    const full = phoneNumber.trim() ? `${code} ${phoneNumber.trim()}` : '';
    const next = { ...form, phone: full };
    setForm(next);
    trigger(() => save(next));
  };

  const handlePhoneNumber = (num: string) => {
    setPhoneNumber(num);
    const full = num.trim() ? `${countryCode} ${num.trim()}` : '';
    const next = { ...form, phone: full };
    setForm(next);
    trigger(() => save(next));
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">Personal Information</h2>
        <SaveButton status={status} onSave={() => flush(() => save(form))} />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* First Name + Last Name */}
        <Input
          label="First Name"
          placeholder="Jane"
          value={firstName}
          onChange={(e) => { setFirstName(e.target.value); handleNameChange(e.target.value, lastName); }}
        />
        <Input
          label="Last Name"
          placeholder="Doe"
          value={lastName}
          onChange={(e) => { setLastName(e.target.value); handleNameChange(firstName, e.target.value); }}
        />

        {/* Email */}
        <Input
          label="Email"
          type="email"
          placeholder="jane@example.com"
          value={form.email ?? ''}
          onChange={(e) => handleChange('email', e.target.value)}
        />

        {/* Phone with country code */}
        <div className="flex flex-col gap-1">
          <label className="block text-sm font-medium text-gray-700">Phone</label>
          <div className="flex gap-2">
            <select
              value={countryCode}
              onChange={(e) => handleCountryCode(e.target.value)}
              className="w-32 shrink-0 rounded-lg border border-gray-300 bg-white px-2 py-2 text-sm text-gray-700 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            >
              {COUNTRY_CODES.map((c) => (
                <option key={c.code} value={c.code} title={c.name}>
                  {c.label}
                </option>
              ))}
            </select>
            <input
              type="tel"
              placeholder="98765 43210"
              value={phoneNumber}
              onChange={(e) => handlePhoneNumber(e.target.value)}
              className="min-w-0 flex-1 rounded-lg border border-gray-300 px-3 py-2 text-sm placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
            />
          </div>
        </div>

        {/* Remaining fields: location, linkedin, github, portfolio, website */}
        {OTHER_FIELDS.map((f) => (
          <Input
            key={f.key}
            label={f.label}
            type={f.type ?? 'text'}
            placeholder={f.placeholder}
            value={(form[f.key] as string) ?? ''}
            onChange={(e) => handleChange(f.key, e.target.value)}
          />
        ))}
      </div>
    </div>
  );
}
