# English examples: user guide

## Replacing jargon

| Jargon | Say this to the user |
|---|---|
| cache | saved data |
| token | sign-in code |
| API key | connection code |
| sync | updates on all your devices automatically |
| authenticate | sign in |
| two-factor authentication | an extra check with a code sent to your phone |
| session expired | the app asks you to sign in again |
| backup | a saved copy |
| restore | get it back from the saved copy |
| configure | set up, change the settings |
| firmware | the software inside the device |
| server | (leave out if not needed) |
| log | activity history |

If a term **appears on the screen** (for example a button labeled "Token"), use that exact word and explain it once.

## Bad → good pairs

### 1. A step with many actions

**Bad:** Please navigate to the settings area, then locate the account section and proceed to change your password by entering your old and new passwords.
**Good:**
1. Click **Settings**.
2. Select **Account**.
3. Click **Change password**.
4. Enter your old password, then your new password.
5. Click **Save**. You will see "Password changed".

### 2. Mechanism → result

**Bad:** The app uses a background synchronization mechanism to automatically update data between devices through a cloud server.
**Good:** Edit on your phone. Your computer updates too. You don't need to do anything.

### 3. Jargon

**Bad:** If your token expires, you will need to re-authenticate.
**Good:** If the app says your sign-in has expired, sign in again.

### 4. Warning

**Bad:**
1. Open the album.

Please note that deleting an album may, in some circumstances, result in it being unrecoverable. You should also be aware of the effect of turning off backup.

2. Tap **Delete album**.
3. Turn off **Backup**.

**Good:**
1. Open the album.
2. You cannot get a deleted album back. Tap **Delete album**.
3. Turn off **Backup**. New photos then stay only on your phone.

**Fault:** A paragraph breaks the list, and the reader sees the risk away from the step.
**Fix:** Start the step with the warning when the action cannot be undone. Put any other consequence after the action.

### 5. Handling errors

**Bad:** In the event of an error, please verify your network connection or contact technical support for assistance.
**Good:**

```markdown
### The app shows "Can't connect"

Your phone has probably lost its Wi-Fi connection.

1. Open **Settings** on your phone.
2. Tap **Wi-Fi**.
3. Choose your home network.
4. Go back to the app and tap **Try again**.
```

**Fault:** The reader does not learn which message this is about, why it appears or how to fix it.
**Fix:** Name the message, give the likely cause from the brief, and write every step of the fix.

### 6. Describing a feature with adjectives

**Bad:** The reporting feature offers a wide range of options that enable users to comprehensively analyze their data.
**Good:** Use **Reports** to see how much you sold this month.

### 7. Dumping the mechanism (a common fault)

**Bad:** When you click Send, the request is added to a processing queue. A background process picks it up, validates the data, and writes it to the database. You are then notified of the result by email.
**Good:** Click **Send**. A few minutes later, you get an email with the result.
**Rule:** Ask "why does the user need to know this?" If there is no reason, delete it.

### 8. Wrong button name

**Bad:** Press the confirm button to save your changes.
**Good:** Click **Save**.

### 9. Prerequisite

**Bad:** Before proceeding, you must ensure that the necessary permissions have been granted to your account.
**Good:** You need to be an **Administrator**. If you don't see the **Add** button, ask an administrator for access.

### 10. Goal

**Bad:** This guide aims to provide users with the information necessary to utilize the report export functionality.
**Good:** This guide shows you how to export a report to an Excel file.

### 11. Fake agency

**Bad:** The settings page decides which alerts you receive.
**Good:** Select which alerts to receive on the **Settings** page.

## Complete sample guide

```markdown
# Make a map of your home for the Moppi robot vacuum

Use this when the robot is new or you have moved home. The robot can then clean one room at a time.

## Before you start
- The robot is on its dock and fully charged.
- The floor is clear of cables and toys.

## Steps
1. Open the **Moppi** app.
2. Tap your robot.
3. Tap **Maps**.
4. Tap **New map**.
5. Open the door of every room. The robot leaves closed rooms off the map.
6. Tap **Start**.
7. Wait until the app shows "Map ready".
8. Tap **Name rooms**.
9. Tap a room on the map.
10. Type a name for the room.
11. Repeat steps 9 and 10 for each of the other rooms.
12. Tap **Save**. The map appears under **My maps**.

## If something goes wrong

### The app shows "Robot not on dock"

The robot can start a map only from its dock. Someone has probably moved it.

Put the robot back on the dock. When the light turns green, tap **Start** again.

### A room is missing from the map

The door was probably closed when the robot passed.

1. Open the door of the missing room.
2. Put the robot back on its dock.
3. Tap **Maps**, then tap the new map.
4. Tap **Add room**. The robot goes out again and adds the room.
```

## Your own samples

<!-- Paste a guide you wrote well, and AI sentences that explain too much with your short version. -->
