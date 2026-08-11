#!/usr/bin/env python3
"""Download product-UI images for the creator-card previews teardown.

Same pattern as minisocial-cohley-deadlines/fetch-shots.py: download each
URL into web-shots/, resize png/jpg to max 1400px wide via sips, write
web-shots/manifest.json. Re-runnable; skips files already present.
"""
import json, os, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "web-shots")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

# (filename, url, platform, shows, found_on)
SHOTS = [
    # --- Insense (help center, dashly CDN) ---
    ("insense-marketplace-card.jpg",
     "https://files.dashly.app/knowledge-bases-images/articles/7481/7481-1702927515591-9d1hl3gl.jpg",
     "Insense", "Creator thumbnail card layout in the Creators Marketplace",
     "https://help.insense.pro/4222"),
    ("insense-marketplace-grid.png",
     "https://files.dashly.app/knowledge-bases-images/articles/7481/7481-1702927514817-7e4pbo71.png",
     "Insense", "Creators Marketplace grid overview",
     "https://help.insense.pro/4222"),
    ("insense-profile-metrics.gif",
     "https://files.dashly.app/knowledge-bases-images/articles/7481/7481-1702927872962-wahvtwyu.gif",
     "Insense", "Animated view of creator metrics inside the Insense profile",
     "https://help.insense.pro/article/4327"),
    ("insense-brief-filters.png",
     "https://files.dashly.app/knowledge-bases-images/articles/7481/7481-1727704642155-d86e1u21.png",
     "Insense", "Creator filtering options in brief setup",
     "https://help.insense.pro/4336"),
    ("insense-portfolios-marketing.avif",
     "https://cdn.prod.website-files.com/633308aadb76cf62fdcd1362/69c52cc5107ee154e72d78db_portfolios.avif",
     "Insense", "Creator profile portfolios view (marketing)",
     "https://insense.pro/platform/creator-marketplace"),
    # --- JoinBrands (Intercom, signed URLs - expire) ---
    ("joinbrands-applicants-dashboard.png",
     "https://downloads.intercomcdn.com/i/o/vpyutqn9/2435466984/58abcfda86449a2b83b5a3d9142a/applicants.png?expires=1786490100&signature=f968080f5f7874e2d3e1edd78c55d6413dd390f93664a7aac8d4b4230350bdbf&req=diQkE814m4hXXfMW1HO4zcLWHwQqkuGWIvLQqKEKvMnEjLxz3Zj9GSYPC1Ho%0AxUs0%0A",
     "JoinBrands", "Creator applications dashboard (brand side)",
     "https://help.joinbrands.com/en/articles/14494347-how-joinbrands-works-for-brands"),
    ("joinbrands-approval-screen.png",
     "https://downloads.intercomcdn.com/i/o/vpyutqn9/2435149481/57b20fef280b7b89ac294f1ed1c7/Creator%2Bapproval.png?expires=1786490100&signature=dd33847ae48e4b7be7b61a828bacc544f51fdb9efa1633e702028deb16ddc41d&req=diQkE8h6lIVXWPMW1HO4zYwxd%2F7zB6cAMbg41w%2B%2FRZckE3lkY98EYnZeDijG%0ALf9O%0A",
     "JoinBrands", "Creator approval review screen",
     "https://help.joinbrands.com/en/articles/14494347-how-joinbrands-works-for-brands"),
    ("joinbrands-card-hover-actions.png",
     "https://downloads.intercomcdn.com/i/o/vpyutqn9/2308253765/29ce175bf71e3aad596c1ee4a0d4/image.png?expires=1786490100&signature=20533c2ee40db6f57f0df581aa01d4e156ea0bb2bc2942bf5786b5b6b7241329&req=diMnHst7noZZXPMW1HO4zQRAL8wQmpO%2BjXeWUaI59ftNR91HVgbKDIZSeunH%0AohYN%0A",
     "JoinBrands", "Creator card hover quick actions (Hire / Favorites / Hide)",
     "https://help.joinbrands.com/en/articles/6805923-brands-creators-marketplace"),
    ("joinbrands-portfolio-content.png",
     "https://downloads.intercomcdn.com/i/o/vpyutqn9/2448466725/01bf24aa20e0532bac00e306dbd2/content.png?expires=1786490100&signature=f05deaa6eabb9bc2d31cc7c489e46c4c815d2f70ffb1cd9852d9411696b27d38&req=diQjHs14m4ZdXPMW1HO4zaBqyqNVn4sWL%2F7tLJwugtvXVL2POf2DVHtnnp8Q%0AicNWEFL686K5dwRNE5U%3D%0A",
     "JoinBrands", "Portfolio content-upload section of a creator profile",
     "https://help.joinbrands.com/en/articles/8178960-creators-new-creators-portfolio-design"),
    # --- Billo (Intercom) ---
    ("billo-application-review.png",
     "https://downloads.intercomcdn.com/i/o/pu1mxg2b/1347422234/ffc897a74aab21bda036d63f723b/Screenshot+2025-01-23+at+7_13_07%E2%80%AFAM.png",
     "Billo", "Brand-side application review interface",
     "https://help.billo.app/en/articles/4775361-reviewing-creator-applications"),
    ("billo-hide-application.png",
     "https://downloads.intercomcdn.com/i/o/pu1mxg2b/1349612238/5f922afdb3abaef8bfd875183f05/Screenshot+2025-01-24+at+11_58_21%E2%80%AFAM.png",
     "Billo", "Hide/dismiss application popup",
     "https://help.billo.app/en/articles/4775361-reviewing-creator-applications"),
    ("billo-invite-creators.png",
     "https://downloads.intercomcdn.com/i/o/pu1mxg2b/1482021001/1c0ae9fb1b7d047163b8dbda91c9/Screenshot+2025-04-18+at+9_36_53%E2%80%AFAM.png?expires=1786490100&signature=54e634b5231587977bbb89042990c93fcc621130be5fc07f60b122641bc63e78&req=dSQvFMl8nIFfWPMW1HO4zXKakuu540izyIgDmcdnPwdAzg%2FRHLXOVldCRRQB%0AFujS%0A",
     "Billo", "Creator selection/invite interface",
     "https://help.billo.app/en/articles/10078845-how-do-i-invite-creators-to-my-briefs"),
    ("billo-previous-hires.png",
     "https://downloads.intercomcdn.com/i/o/pu1mxg2b/1374604523/653b8f1d046f0de0a47fba7f873d/Screenshot+2025-02-11+at+10_53_10%E2%80%AFAM.png?expires=1786490100&signature=214795a43d9f6869722f75cb7f228be70c59ba78ca430c17607534112391dffb&req=dSMgEs9%2BmYRdWvMW1HO4zZY13MPWD%2FNbFn2rkuSXvBecOJTTsXEz7VeCeFek%0AScXT1ym3eQI7%2Fa4Ggc8%3D%0A",
     "Billo", "Previous-hires selection interface",
     "https://help.billo.app/en/articles/10078845-how-do-i-invite-creators-to-my-briefs"),
    # --- soona / Trend ---
    ("soona-applications-tab.png",
     "https://support.soona.co/hs-fs/hubfs/Screen%20Shot%202025-01-06%20at%209.00.49%20AM.png?width=688&height=348&name=Screen%20Shot%202025-01-06%20at%209.00.49%20AM.png",
     "soona (Trend)", "Applications tab with creator application rows",
     "https://support.soona.co/campaign-management"),
    ("soona-campaign-summary.png",
     "https://support.soona.co/hs-fs/hubfs/Screen%20Shot%202025-01-06%20at%208.51.49%20AM.png?width=688&height=349&name=Screen%20Shot%202025-01-06%20at%208.51.49%20AM.png",
     "soona (Trend)", "Campaign dashboard Summary/Creative Brief tab",
     "https://support.soona.co/campaign-management"),
    ("soona-approvals-tab.png",
     "https://support.soona.co/hs-fs/hubfs/Screen%20Shot%202025-01-06%20at%209.07.10%20AM.png?width=688&height=455&name=Screen%20Shot%202025-01-06%20at%209.07.10%20AM.png",
     "soona (Trend)", "Approvals/content review tab",
     "https://support.soona.co/campaign-management"),
    ("soona-campaigns-dashboard.webp",
     "https://cdn.prod.website-files.com/622488277ab5ee818d179d9f/69f1258e4d03e2550a3e05db_Dashboard%20-%20Campaigns.webp",
     "soona (Trend)", "soona UGC campaigns dashboard",
     "https://soona.co/blog/trend-is-now-soona-ugc"),
    # --- Twirl ---
    ("twirl-applications-list.avif",
     "https://cdn.prod.website-files.com/64db5aa75d4b6be398d7a2e8/66e37bec1b967fc8f0c5471d_Applications.avif",
     "Twirl", "Creator applications list UI",
     "https://www.usetwirl.com/ugc-platform"),
    ("twirl-creator-card.avif",
     "https://cdn.prod.website-files.com/64db5aa75d4b6be398d7a2e8/66e37c7a882677f3f90abc34_Card.avif",
     "Twirl", "Individual creator profile card UI",
     "https://www.usetwirl.com/ugc-platform"),
    ("twirl-submissions.avif",
     "https://cdn.prod.website-files.com/64db5aa75d4b6be398d7a2e8/668457fae676fabedecd48c2_Submissions.avif",
     "Twirl", "Video submissions UI",
     "https://www.usetwirl.com/find-ugc-creators"),
    ("twirl-pitch-example.png",
     "https://downloads.intercomcdn.com/i/o/1132602600/34a800f38c273b0b9b8f0141/Screenshot+2024-08-02+at+10_34_54%E2%80%AFAM.png",
     "Twirl", "Application pitch structure creators submit",
     "https://intercom.help/twirl/en/articles/6887790-what-pitch-should-i-leave-on-my-application"),
    # --- Influee ---
    ("influee-applications.png",
     "https://influeewebsiteassets.b-cdn.net/images/a4fa48d2a404d44d4dce16d45a22a49d794e71e4-1371x1140.png?width=992&quality=75&format=webp",
     "Influee", "Creator applications / portfolio review UI",
     "https://influee.co/features/ugc-management"),
    ("influee-proposals.png",
     "https://influeewebsiteassets.b-cdn.net/images/f5c74da5f9c67552b1c3ec13f02d0d7efe79bf32-1659x951.png?width=3840&quality=75&format=webp",
     "Influee", "Proposal negotiation interface",
     "https://influee.co/features/ugc-management"),
    ("influee-portfolio-review.png",
     "https://influeewebsiteassets.b-cdn.net/images/34150c2b3c372b0d8aa94a31dd173d819bccb9c3-914x760.png",
     "Influee", "Portfolio review step of creator vetting",
     "https://influee.co/features/ugc-marketplace"),
    # --- #paid ---
    ("hashtagpaid-audience-panel.png",
     "https://influencermarketinghub.com/wp-content/uploads/2020/02/Handraise_Audience_TikTok-433x1024.png",
     "#paid", "Audience metrics panel for a TikTok creator during handraise review",
     "https://influencermarketinghub.com/paid/"),
    ("hashtagpaid-concepts.png",
     "https://influencermarketinghub.com/wp-content/uploads/2020/02/Content_Approval_Concepts-1024x640.png",
     "#paid", "Campaign concept/content-type approval workflow",
     "https://influencermarketinghub.com/paid/"),
    # --- TikTok Creator Marketplace ---
    ("ttcm-search-cards.avif",
     "https://cdn.prod.website-files.com/63874ef1f4b3097683e1c93b/697b5aebe4e5828b12103c6d_2f4a2300.avif",
     "TikTok Creator Marketplace", "Creator Search: filter bar + creator cards with Reach/Avg Views/audience strip",
     "https://www.socialsnowball.io/post/tiktok-creator-marketplace-explained"),
    ("ttcm-profile-samplevideos.avif",
     "https://cdn.prod.website-files.com/63874ef1f4b3097683e1c93b/697b5aebe4e5828b12103c73_b59b5e1b.avif",
     "TikTok Creator Marketplace", "Creator profile: most-recent-30-videos metrics + Sample Videos w/ Most recent/Most popular",
     "https://www.socialsnowball.io/post/tiktok-creator-marketplace-explained"),
    ("ttcm-discover-landing.png",
     "https://images.ctfassets.net/az3stxsro5h5/5zv65HuR9cAMBaVcMPFVoo/a5848f14263831ff8bc5b2181107928a/Copy_of_TEMPLATE___Landscape__3_.png",
     "TikTok Creator Marketplace", "Logged-out Discover creators landing with vertical creator-video tiles",
     "https://later.com/blog/tiktok-influencer-marketplace/"),
    # --- Meta / Instagram Creator Marketplace ---
    ("meta-marketplace-search.jpg",
     "https://about.fb.com/wp-content/uploads/2024/02/01_Find-Creators-to-Partner-with.jpg?w=960",
     "Instagram Creator Marketplace", "Official Meta screenshot: search cards w/ 3 content thumbnails + audience strip",
     "https://about.fb.com/news/2024/02/creator-marketplace-for-brands-and-creators-to-collaborate-on-instagram/"),
    ("meta-marketplace-recommendations.jpg",
     "https://about.fb.com/wp-content/uploads/2024/02/02_matchmaking-pro.jpg?w=960",
     "Instagram Creator Marketplace", "Official screenshot: Recommendations w/ reason lines",
     "https://about.fb.com/news/2024/02/creator-marketplace-for-brands-and-creators-to-collaborate-on-instagram/"),
    ("meta-marketplace-search-hires.jpg",
     "https://funnel.io/hs-fs/hubfs/creator.jpeg?width=1388&height=800&name=creator.jpeg",
     "Instagram Creator Marketplace", "Search UI at high res, 6 cards fully visible",
     "https://funnel.io/blog/instagrams-creator-marketplace"),
    # --- YouTube BrandConnect / Creator Partnerships ---
    ("youtube-mediakit.png",
     "https://cdn.prod.website-files.com/649713df4c1b19e55ce7927f/670d8d5c2f4b17305794030f_670d8bcd4d44b05dc0ec951d_youtube-brandconnect-example.png",
     "YouTube BrandConnect", "Full Media Kit: channel stats, demographics, Branded content videos + Featured videos",
     "https://www.influencer-hero.com/blogs/youtube-brandconnect-a-complete-guide-for-brands-to-maximize-influencer-partnerships"),
]

def main():
    os.makedirs(OUT, exist_ok=True)
    manifest, fails = [], []
    for fname, url, platform, shows, found_on in SHOTS:
        dest = os.path.join(OUT, fname)
        if not os.path.exists(dest):
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": found_on})
            try:
                with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
                    f.write(r.read())
            except Exception as e:
                print(f"FAIL {fname}: {e}", file=sys.stderr)
                fails.append(fname)
                continue
            if fname.endswith((".png", ".jpg", ".jpeg")):
                subprocess.run(["sips", "--resampleWidth", "1400", dest],
                               capture_output=True)
        manifest.append({"file": fname, "platform": platform, "shows": shows,
                         "source": url.split("?")[0], "found_on": found_on})
        print(f"OK   {fname}")
    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print(f"\n{len(manifest)} ok, {len(fails)} failed: {fails}")

if __name__ == "__main__":
    main()
