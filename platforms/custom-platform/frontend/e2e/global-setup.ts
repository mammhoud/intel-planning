import { execFileSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

/**
 * Playwright global setup — make the authenticated account real before any
 * test starts.
 *
 * `playwright.config.ts` supplies E2E_USER_EMAIL / E2E_USER_PASSWORD (using a
 * local fallback pair when they are not set) and this setup runs the Django
 * `seed_e2e_user` command. The command is idempotent, resets the password and
 * marks the allauth address verified/primary, which is required because this
 * project enforces mandatory email verification.
 */
const HERE = path.dirname(fileURLToPath(import.meta.url));
const BACKEND_DIR = path.resolve(HERE, '../../backend');

function resolvePython(): string {
  const candidates = [
    process.env.E2E_PYTHON,
    path.resolve(BACKEND_DIR, '.venv/bin/python'),
    path.resolve(BACKEND_DIR, '.venv/Scripts/python.exe'),
    process.env.VIRTUAL_ENV
      ? path.join(process.env.VIRTUAL_ENV, 'bin/python')
      : undefined,
    path.resolve(HERE, '../../../../.venv/bin/python'),
  ].filter((candidate): candidate is string => Boolean(candidate));

  return candidates.find((candidate) => existsSync(candidate)) || 'python3';
}

export default async function globalSetup() {
  const email = process.env.E2E_USER_EMAIL;
  const password = process.env.E2E_USER_PASSWORD;
  if (!email || !password) {
    throw new Error(
      'E2E_USER_EMAIL / E2E_USER_PASSWORD were not supplied by playwright.config.ts.',
    );
  }

  const args = ['manage.py', 'seed_e2e_user'];
  // DEBUG is normally on for the E2E stack. In a non-debug environment the
  // command deliberately refuses a known test password unless explicitly
  // allowed by the operator.
  if (process.env.E2E_SEED_FORCE === '1') args.push('--force');

  execFileSync(resolvePython(), args, {
    cwd: BACKEND_DIR,
    env: {
      ...process.env,
      E2E_USER_EMAIL: email,
      E2E_USER_PASSWORD: password,
    },
    stdio: 'inherit',
  });

  // Moderator credentials default to the same identities playwright.config.ts
  // advertises, so the role-gated browser test runs in the full suite without
  // manual env setup. Provisioning is unconditional (not gated on env vars)
  // so the moderator account is always present.
  const moderatorEmail =
    process.env.E2E_MODERATOR_EMAIL || 'e2e-moderator@custom-platform';
  const moderatorPassword =
    process.env.E2E_MODERATOR_PASSWORD ||
    process.env.E2E_USER_PASSWORD ||
    'e2e-moderator-password';
  process.env.E2E_MODERATOR_EMAIL = moderatorEmail;
  process.env.E2E_MODERATOR_PASSWORD = moderatorPassword;

  execFileSync(
    resolvePython(),
    [
      'manage.py',
      'seed_e2e_user',
      '--email',
      moderatorEmail,
      '--password',
      moderatorPassword,
      '--role',
      'Moderator',
      ...(process.env.E2E_SEED_FORCE === '1' ? ['--force'] : []),
    ],
    {
      cwd: BACKEND_DIR,
      env: {
        ...process.env,
        E2E_USER_EMAIL: moderatorEmail,
        E2E_USER_PASSWORD: moderatorPassword,
      },
      stdio: 'inherit',
    },
  );

  // ── PL-138 role matrix: teacher + editor accounts ──────────────────────
  // The controls/messaging pass added role-gated surfaces: the teaching
  // dashboard and course-description editor (object-level: instructor or
  // `course.manage`), the chat inbox/thread (course + workspace), and the
  // lesson video/quiz player. Those need three identities besides the default
  // learner: a course instructor, an Editor (course manager without
  // ownership), and the Moderator already seeded above.
  const teacherEmail = process.env.E2E_TEACHER_EMAIL || 'e2e-teacher@custom-platform';
  const teacherPassword = process.env.E2E_TEACHER_PASSWORD || E2E_USER_PASSWORD;
  process.env.E2E_TEACHER_EMAIL = teacherEmail;
  process.env.E2E_TEACHER_PASSWORD = teacherPassword;

  const editorEmail = process.env.E2E_EDITOR_EMAIL || 'e2e-editor@custom-platform';
  const editorPassword = process.env.E2E_EDITOR_PASSWORD || E2E_USER_PASSWORD;
  process.env.E2E_EDITOR_EMAIL = editorEmail;
  process.env.E2E_EDITOR_PASSWORD = editorPassword;

  // The flagship seeded course is the teaching/quiz/chat fixture. Both the
  // teacher and the learner are enrolled in it: the enrollment is what opens
  // the lesson reader and the course conversation for each identity, while
  // `--instructor-of` decides who may edit the description. The editor account
  // is a course manager without owning (or watching) any course.
  const courseSlug = process.env.E2E_LEARNING_COURSE_SLUG || 'ship-django-products';

  for (const [email, password, extraArgs] of [
    [teacherEmail, teacherPassword, ['--instructor-of', courseSlug, '--enroll-in', courseSlug]],
    [editorEmail, editorPassword, ['--role', 'Editor']],
    [email, password, ['--enroll-in', courseSlug]],
  ] as Array<[string, string, string[]]>) {
    execFileSync(
      resolvePython(),
      [
        'manage.py',
        'seed_e2e_user',
        '--email',
        email,
        '--password',
        password,
        ...extraArgs,
        ...(process.env.E2E_SEED_FORCE === '1' ? ['--force'] : []),
      ],
      {
        cwd: BACKEND_DIR,
        env: { ...process.env, E2E_USER_EMAIL: email, E2E_USER_PASSWORD: password },
        stdio: 'inherit',
      },
    );
  }
  process.env.E2E_LEARNING_COURSE_SLUG = courseSlug;
}
