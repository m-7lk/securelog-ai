لا # 04 - Full Generator Plan

## Size and Seed
- Time span: 14 days of login events.
- Accounts: 50 user accounts.
- Fixed seed: Use one fixed random seed number so running the generator again produces the exact same data.

## Normal Habits
- Each account has simple normal habits, like usual login hours or a usual country.
- Most events follow normal activity so there is a clear baseline.

## Simple Scenarios
- Brute force: many failed login attempts on one account in a short time.
- Password spraying: failed attempts across many accounts using a few common passwords.
- Impossible travel: logins for the same account from two far places too close together in time.
- Success after fail: a successful login right after failed attempts.
- Evaluation split: keep each incident separated in its own evaluation section or slice.