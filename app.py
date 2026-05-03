from flask import Flask, render_template, request

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    terms_text = request.form.get("terms_text")

    if not terms_text or len(terms_text) < 50:
        error = "Please paste at least a few sentences of Terms and Conditions!"
        return render_template("index.html", error=error)

    terms_lower = terms_text.lower()

    flagged_clauses = []

    if any(word in terms_lower for word in ["sell your data", "sell your personal", "sell user data", "sold to third parties"]):
        flagged_clauses.append({
            "title": "Data Selling",
            "description": "This company may sell your personal data to other companies.",
            "severity": "high"
        })

    if any(word in terms_lower for word in ["binding arbitration", "waive your right to a jury", "class action", "arbitration clause"]):
        flagged_clauses.append({
            "title": "Forced Arbitration",
            "description": "You give up your right to sue them in court. Disputes go to arbitration instead.",
            "severity": "high"
        })

    if any(word in terms_lower for word in ["terminate your account", "suspend your account", "delete your account at any time", "cancel your account without notice"]):
        flagged_clauses.append({
            "title": "Account Termination Without Warning",
            "description": "They can delete or suspend your account whenever they want without telling you first.",
            "severity": "high"
        })

    if any(word in terms_lower for word in ["share your information with third parties", "share your data with", "disclose your information", "third-party partners"]):
        flagged_clauses.append({
            "title": "Data Sharing With Third Parties",
            "description": "Your information can be shared with other companies outside of this one.",
            "severity": "medium"
        })

    if any(word in terms_lower for word in ["retain your data", "retain your information", "keep your data", "data retention", "retain personal information"]):
        flagged_clauses.append({
            "title": "Long Data Retention",
            "description": "They hold onto your personal data for a long time, sometimes even after you delete your account.",
            "severity": "medium"
        })

    if any(word in terms_lower for word in ["modify these terms", "update these terms", "change these terms", "update this policy", "change this policy"]):
        flagged_clauses.append({
            "title": "Terms Can Change Anytime",
            "description": "They can update the rules whenever they want. Continuing to use the app means you automatically agree.",
            "severity": "medium"
        })

    if any(word in terms_lower for word in ["targeted advertising", "advertising partners", "serve you ads", "personalized ads", "behavioral advertising"]):
        flagged_clauses.append({
            "title": "Targeted Advertising",
            "description": "Your data is used to show you personalized ads, possibly shared with ad companies.",
            "severity": "medium"
        })

    if any(word in terms_lower for word in ["automatically renew", "auto-renew", "auto renew", "recurring charge", "automatically charged"]):
        flagged_clauses.append({
            "title": "Auto Renewal",
            "description": "Your subscription renews automatically and you will be charged unless you cancel first.",
            "severity": "medium"
        })

    if any(word in terms_lower for word in ["collect your location", "location data", "gps data", "precise location"]):
        flagged_clauses.append({
            "title": "Location Tracking",
            "description": "This app collects your location data.",
            "severity": "medium"
        })

    if any(word in terms_lower for word in ["no refund", "non-refundable", "all sales final", "we do not offer refunds"]):
        flagged_clauses.append({
            "title": "No Refunds",
            "description": "You cannot get your money back once you pay.",
            "severity": "medium"
        })

    if any(word in terms_lower for word in ["license to use your content", "royalty-free license", "sublicensable", "worldwide license"]):
        flagged_clauses.append({
            "title": "They Can Use Your Content",
            "description": "Anything you post or upload they may have a license to use for free.",
            "severity": "low"
        })

    if any(word in terms_lower for word in ["cookies", "cookie policy", "tracking cookies", "use cookies"]):
        flagged_clauses.append({
            "title": "Cookie Tracking",
            "description": "This site uses cookies to track your activity on their platform.",
            "severity": "low"
        })

    if any(word in terms_lower for word in ["indemnify", "indemnification", "hold harmless", "you agree to indemnify"]):
        flagged_clauses.append({
            "title": "You Cover Their Legal Costs",
            "description": "If someone sues them because of something you did, you might have to pay their legal bills.",
            "severity": "low"
        })

    high_count = sum(1 for f in flagged_clauses if f["severity"] == "high")
    medium_count = sum(1 for f in flagged_clauses if f["severity"] == "medium")
    num_flags = len(flagged_clauses)
    word_count = len(terms_text.split())

    if high_count >= 2:
        privacy_score = 1
        score_label = "Alarming"
        score_explanation = "Multiple serious red flags found. Be very careful with this service."
    elif high_count == 1 and medium_count >= 2:
        privacy_score = 2
        score_label = "Poor"
        score_explanation = "There are some serious issues with how this company handles your data."
    elif high_count == 1 or medium_count >= 3:
        privacy_score = 3
        score_label = "Mixed"
        score_explanation = "Some concerning clauses were found but nothing too extreme."
    elif medium_count >= 1:
        privacy_score = 4
        score_label = "Good"
        score_explanation = "Only minor concerns found. This looks fairly reasonable."
    else:
        privacy_score = 5
        score_label = "Excellent"
        score_explanation = "No major red flags found. This looks like a user-friendly policy."

    if num_flags == 0:
        summary = "This document looks pretty clean. No major red flags were found. Always read the full thing yourself just to be safe."
    elif high_count >= 2:
        summary = "This is a concerning document. We scanned " + str(word_count) + " words and found " + str(num_flags) + " issues including some serious ones. Think carefully before agreeing to this."
    elif high_count == 1:
        summary = "This document has one serious issue and a few smaller ones. We found " + str(num_flags) + " total flags across " + str(word_count) + " words. Read the flagged sections carefully before signing up."
    else:
        summary = "This document is mostly okay but has " + str(num_flags) + " things worth knowing about. We scanned " + str(word_count) + " words and flagged some common issues. Nothing too alarming."

    result = {
        "summary": summary,
        "privacy_score": privacy_score,
        "score_label": score_label,
        "score_explanation": score_explanation,
        "flagged_clauses": flagged_clauses
    }

    return render_template("results.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)