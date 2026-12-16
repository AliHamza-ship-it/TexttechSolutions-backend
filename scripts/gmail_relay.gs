/**
 * Text Tech - Gmail relay (Google Apps Script)
 *
 * Paste this into https://script.google.com  (New project), change SECRET, then:
 *   1. Run the function  authorize  once and accept the permission screen.
 *   2. Deploy > New deployment > type: Web app
 *        Execute as: Me          Who has access: Anyone
 *   3. Copy the Web app URL (ends in /exec)  ->  GMAIL_RELAY_URL on Railway
 *      and the SECRET below                  ->  GMAIL_RELAY_TOKEN on Railway
 *
 * Mail is sent from the Google account that owns this script. Normal Gmail: 100 recipients/day.
 */
const SECRET = "PUT-A-LONG-RANDOM-SECRET-HERE"; // 32+ random characters; the same value goes into GMAIL_RELAY_TOKEN

function doPost(e) {
  try {
    const data = JSON.parse(e.postData.contents);
    if (!SECRET || SECRET.indexOf("PUT-A-LONG") === 0) return reply_({ ok: false, error: "Set SECRET in the script first." });
    if (data.token !== SECRET) return reply_({ ok: false, error: "Invalid token." });
    if (!data.to || !data.subject) return reply_({ ok: false, error: "Missing 'to' or 'subject'." });

    const options = { to: data.to, subject: data.subject, body: data.text || "", name: data.name || "Text Tech" };
    if (data.html) options.htmlBody = data.html;
    if (data.replyTo) options.replyTo = data.replyTo;
    MailApp.sendEmail(options);
    return reply_({ ok: true, remaining: MailApp.getRemainingDailyQuota() });
  } catch (err) {
    return reply_({ ok: false, error: String(err && err.message ? err.message : err) });
  }
}

// Open the web app URL in a browser: it should say the relay is running.
function doGet() {
  return reply_({ ok: true, service: "texttech-gmail-relay", remaining: MailApp.getRemainingDailyQuota() });
}

// Run this ONCE from the editor so Google asks you to allow sending email.
function authorize() {
  Logger.log("Emails left today: " + MailApp.getRemainingDailyQuota());
}

function reply_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
