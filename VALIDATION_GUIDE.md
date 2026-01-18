# Test Claim Data - Use These Values

## Claim Submission Form - Working Example

Fill the form with these values:

### Field Values:
- **Policy Number**: `POL-2024-0001` (any format with uppercase letters/numbers/hyphens, 5+ chars)
- **Policy Type**: `Auto` (options: Auto, Health, Home, Dental, Travel)
- **Claim Amount**: `5000`
- **Claim Reason**: `accident` (options from dropdown)
- **Claim Description**: `Vehicle collision on highway`
- **Claim Date**: `2024-01-15` (cannot be future date)
- **Your Age**: `45` (between 18-120)
- **Years as Customer**: `8` (minimum 1)
- **Previous Claims**: `0` (optional, 0-10)

## Why Validation Was Failing

### Issues Fixed:
1. ✅ **Policy Number Format** - Was too strict (POL-YYYY-XXXX). Now accepts any format with uppercase letters, numbers, hyphens (5+ chars)
2. ✅ **Claim Reason** - Now properly converts to lowercase and accepts: accident, theft, vandalism, fire, flood, medical_expense, property_damage, illness, injury
3. ✅ **Missing Fields Validation** - Added client-side validation for all required fields
4. ✅ **Years as Customer** - Now has default value of 1, better error checking
5. ✅ **Better Error Messages** - Backend now logs detailed validation errors

## How to Debug if Still Failing

### Step 1: Open Browser Console (F12)
Look for messages like:
```
Submitting claim data: {policy_number: "POL-2024-0001", claim_amount: 5000, ...}
Claim submission error: Validation failed: {field: "error message"}
```

### Step 2: Check Exact Validation Error
The error message will tell you which field failed, e.g.:
- `"policy_number": "Invalid policy number format"`
- `"claim_reason": "Invalid claim reason. Valid options: accident, theft, ..."`
- `"policyholder_age": "Age must be between 18 and 120"`

### Step 3: Correct the Field
Fix the field according to the error message and resubmit

## Valid Claim Reasons

These are the ONLY valid claim reasons that work:
- `accident`
- `theft`
- `vandalism`
- `fire`
- `flood`
- `damage`
- `medical_expense`
- `surgery`
- `emergency`
- `prescription`
- `dental_procedure`
- `vision_care`
- `illness`
- `injury`
- `hospitalization`
- `property_damage`
- `water_damage`
- `storm_damage`

## Valid Policy Types

- `Auto`
- `Health`
- `Home`
- `Dental`
- `Travel`

## Age Range

- **Minimum**: 18 years
- **Maximum**: 120 years

## Claim Amount

- **Minimum**: 0.01 USD
- **Maximum**: 999,999.99 USD

---

**After restart, test with**: POL-2024-0001 | Auto | 5000 | accident
