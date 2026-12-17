#!/usr/bin/env python3

from html import escape


class EmailTemplate:

    def __init__(self):
        pass

    @staticmethod
    def preconference_template(member_name: str):
        return f"""
    <html>
<body style="font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; line-height: 1.6; color: #333; background-color: #f4f4f4; padding: 20px;">
    <div style="max-width: 600px; margin: auto; background: #ffffff; border: 1px solid #ddd; border-radius: 8px; overflow: hidden;">
        <div style="text-align: center; padding: 20px; background-color: #f8fcf9;">
            <img src="https://my.cison.org.ng/members/wp-content/uploads/2024/09/CISON-Icon.jpg" alt="CISON Logo" style="max-width: 120px; height: auto;">
        </div>
        
        <div style="padding: 30px;">
            <h2 style="color: #1A693D; margin-top: 0;">Thank You for Attending!</h2>
            <p>Dear <strong>{member_name}</strong>,</p>
            <p>On behalf of the <strong>Chartered Institute of Statisticians of Nigeria (CISON)</strong>, we sincerely appreciate your participation in the 2025 Pre-Conference.</p>
            
            
            <div style="background-color: #f0f7f2; padding: 15px; border-left: 5px solid #1A693D; margin: 20px 0;">
                <p style="margin: 0;">We have attached your Certificate of Attendance to this email for your records.</p>
            </div>

            <p>We look forward to seeing you at future events.</p>
            <br>
            <p style="margin-bottom: 0;">Warm regards,</p>
            <strong>CISON </strong>
        </div>
        <div style="background-color: #1A693D; color: #ffffff; text-align: center; padding: 10px; font-size: 12px;">
            Chartered Institute of Statisticians of Nigeria (<b>CISON</b>)
        </div>
    </div>
</body>
</html>
    """

    @staticmethod
    def conference_template(member_name: str):
        return f"""
    <html>
    <body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #222; line-height: 1.6; background-color: #f4f4f4; padding: 20px;">
        <div style="max-width: 600px; margin: auto; background: #ffffff; border-top: 8px solid #1A693D; border-radius: 4px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
            <div style="text-align: center; padding: 25px 20px 10px 20px;">
                <img src="https://my.cison.org.ng/members/wp-content/uploads/2024/09/CISON-Icon.jpg" alt="CISON Logo" style="max-width: 130px; height: auto;">
                <h3 style="color: #1A693D; margin-top: 10px; font-size: 16px; letter-spacing: 1px;">Chartered Institute of Statisticians of Nigeria</h3>
            </div>

            <div style="padding: 20px 40px 40px 40px;">
                <h2 style="color: #1A693D; text-align: center;">Congratulations, {member_name}!</h2>
                <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
                
                <p>Thank you for being part of the <strong>2025 CISON Annual Conference</strong>.</p>
                
                <p>It was a pleasure having you join fellow Statisticians and professionals in Nigeria for last year's technical sessions and workshops.</p>
                
                <div style="background-color: #f0f7f2; padding: 25px; border-radius: 8px; text-align: center; margin: 25px 0; border: 1px solid #d1e7dd;">
                    <p style="margin-bottom: 10px; color: #1A693D; font-size: 1.1em;"><strong>Your Certificate of Participation is attached.</strong></p>
                    <p style="font-size: 0.9em; color: #555;">Please retain this document for your professional records and Continuous Professional Development</p>
                </div>
                
                <p style="margin-top: 30px;">Best Regards,<br>
                Chartered Institute of Statisticians of Nigeria <b>(CISON)</b></p>
            </div>
        </div>
    </body>
    </html>
    """

    @staticmethod
    def first_prs_template():
        return """
        <html>

        <body
            style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #222; line-height: 1.6; background-color: #f4f4f4; padding: 20px;">
            <div
                style="max-width: 600px; margin: auto; background: #ffffff; border-top: 8px solid #1A693D; border-radius: 4px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
                <div style="text-align: center; padding: 25px 20px 10px 20px;">
                    <img src="https://my.cison.org.ng/members/wp-content/uploads/2024/09/CISON-Icon.jpg" alt="CISON Logo"
                        style="max-width: 130px; height: auto;">
                    <h3 style="color: #1A693D; margin-top: 10px; font-size: 16px; letter-spacing: 1px;">Chartered Institute of
                        Statisticians of Nigeria</h3>
                </div>

                <div style="padding: 20px 40px 40px 40px;">
                    <h2 style="color: #1A693D; text-align: center;">Dear member,</h2>
                    <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">

                    <p>Thank you for joining us for CISON’s PRS on <strong>Basic Structural Modelling for Social and Business Research.</strong></p>

                    <p>It was a pleasure to have you in the session. We hope you found the insights both practical and
                        thought-provoking for your professional toolkit.</p>

                    <div
                        style="background-color: #f0f7f2; padding: 25px; border-radius: 8px; text-align: center; margin: 25px 0; border: 1px solid #d1e7dd;">
                        <p style="margin-bottom: 10px; color: #1A693D; font-size: 1.1em;"><strong>Your Certificate of
                                attendance is attached.</strong></p>
                        <p style="font-size: 0.9em; color: #555;">Please retain this document for your professional records and
                            Continuous Professional Development</p>
                    </div>

                    <p style="margin-top: 30px;">Best Regards,<br>
                        Chartered Institute of Statisticians of Nigeria <b>(CISON)</b></p>
                </div>
            </div>
        </body>

        </html>
        """

    @staticmethod
    def second_prs_template(name):
        return f"""
        <html>

        <body
            style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color: #222; line-height: 1.6; background-color: #f4f4f4; padding: 20px;">
            <div
                style="max-width: 600px; margin: auto; background: #ffffff; border-top: 8px solid #1A693D; border-radius: 4px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
                <div style="text-align: center; padding: 25px 20px 10px 20px;">
                    <img src="https://my.cison.org.ng/members/wp-content/uploads/2024/09/CISON-Icon.jpg" alt="CISON Logo"
                        style="max-width: 130px; height: auto;">
                    <h3 style="color: #1A693D; margin-top: 10px; font-size: 16px; letter-spacing: 1px;">Chartered Institute of
                        Statisticians of Nigeria</h3>
                </div>

                <div style="padding: 20px 40px 40px 40px;">
                    <h2 style="color: #1A693D; text-align: center;">Dear {name},</h2>
                    <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">

                    <p>Thank you for joining us for CISON’s PRS on <strong>Basic Structural Modelling for Social and Business Research.</strong></p>

                    <p>It was a pleasure to have you in the session. We hope you found the insights both practical and
                        thought-provoking for your professional toolkit.</p>

                    <div
                        style="background-color: #f0f7f2; padding: 25px; border-radius: 8px; text-align: center; margin: 25px 0; border: 1px solid #d1e7dd;">
                        <p style="margin-bottom: 10px; color: #1A693D; font-size: 1.1em;"><strong>Your Certificate of
                                attendance is attached.</strong></p>
                        <p style="font-size: 0.9em; color: #555;">Please retain this document for your professional records and
                            Continuous Professional Development</p>
                    </div>

                    <p style="margin-top: 30px;">Best Regards,<br>
                        Chartered Institute of Statisticians of Nigeria <b>(CISON)</b></p>
                </div>
            </div>
        </body>

        </html>
        """

    @staticmethod
    def preconference_2026_template(member_name: str) -> str:
        name = escape(member_name)

        return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>2026 CISON Preconference Certificate</title>
        </head>
        <body style="margin:0; padding:20px; font-family:Arial,Helvetica,sans-serif;
                     line-height:1.6; color:#333; background-color:#f4f4f4;">
            <div style="max-width:600px; margin:auto; background:#fff;
                        border:1px solid #ddd; border-radius:8px; overflow:hidden;">

                <div style="text-align:center; padding:25px; background:#f8fcf9;">
                    <img
                        src="https://my.cison.org.ng/members/wp-content/uploads/2024/09/CISON-Icon.jpg"
                        alt="CISON Logo"
                        style="max-width:120px; height:auto;"
                    >
                    <h2 style="color:#1A693D; margin-bottom:0;">
                        2026 CISON Preconference
                    </h2>
                </div>

                <div style="padding:30px;">
                    <h2 style="color:#1A693D; margin-top:0;">
                        Thank You for Participating!
                    </h2>

                    <p>Dear <strong>{name}</strong>,</p>

                    <p>
                        On behalf of the <strong>Chartered Institute of
                        Statisticians of Nigeria (CISON)</strong>, we sincerely
                        appreciate your participation in the 2026 CISON
                        Preconference.
                    </p>

                    <p>
                        We hope the sessions provided valuable insights and
                        practical knowledge to support your professional
                        development in statistics and data analysis.
                    </p>

                    <div style="background:#f0f7f2; padding:20px;
                                border-left:5px solid #1A693D; margin:25px 0;">
                        <p style="margin-top:0;">
                            <strong>Preconference:</strong>
                        </p>
                        <p>
                            Advanced Techniques for Spatial Data Analysis
                            and Interactive Statistical Capacity Building
                        </p>
                        <p><strong>Date:</strong> 12–13 October 2026</p>
                        <p style="margin-bottom:0;">
                            Your Certificate of Attendance is attached
                            to this email.
                        </p>
                    </div>

                    <p>
                        Please keep your certificate for your professional
                        records and Continuous Professional Development (CPD).
                    </p>

                    <p>We look forward to welcoming you to future CISON events.</p>

                    <p>
                        Warm regards,<br>
                        <strong>Chartered Institute of Statisticians of
                        Nigeria (CISON)</strong>
                    </p>
                </div>

                <div style="background:#1A693D; color:#fff; text-align:center;
                            padding:15px; font-size:12px;">
                    Chartered Institute of Statisticians of Nigeria (CISON)
                </div>
            </div>
        </body>
        </html>
        """

    @staticmethod
    def conference_2026_template(member_name: str) -> str:
        name = escape(member_name)

        return f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>2026 CISON Annual Conference Certificate</title>
        </head>
        <body style="margin:0; padding:20px; font-family:Arial,Helvetica,sans-serif;
                     line-height:1.6; color:#222; background:#f4f4f4;">
            <div style="max-width:600px; margin:auto; background:#fff;
                        border:1px solid #ddd; border-top:8px solid #1A693D;
                        border-radius:6px; overflow:hidden;">

                <div style="text-align:center; padding:25px 20px 10px;">
                    <img
                        src="https://my.cison.org.ng/members/wp-content/uploads/2024/09/CISON-Icon.jpg"
                        alt="CISON Logo"
                        style="max-width:130px; height:auto;"
                    >
                    <h3 style="color:#1A693D; margin-top:12px;">
                        Chartered Institute of Statisticians of Nigeria
                    </h3>
                </div>

                <div style="padding:20px 35px 35px;">
                    <h2 style="color:#1A693D; text-align:center;">
                        Thank You, {name}!
                    </h2>

                    <hr style="border:0; border-top:1px solid #eee;
                               margin:20px 0;">

                    <p>
                        Thank you for being part of the
                        <strong>2026 CISON Annual Conference</strong>.
                    </p>

                    <p>
                        We appreciate your participation and contribution
                        to this gathering of statisticians, researchers,
                        academics, and other professionals. We hope the
                        conference sessions and discussions were valuable
                        to your professional growth.
                    </p>

                    <div style="background:#f0f7f2; padding:25px;
                                border-radius:8px; text-align:center;
                                margin:25px 0; border:1px solid #d1e7dd;">
                        <p style="color:#1A693D; font-size:17px;">
                            <strong>
                                Your Certificate of Participation is attached.
                            </strong>
                        </p>
                        <p style="font-size:14px; color:#555; margin-bottom:0;">
                            Please retain your certificate for your
                            professional records and Continuous Professional
                            Development (CPD).
                        </p>
                    </div>

                    <p>
                        Thank you for supporting CISON's commitment to
                        advancing statistical practice and professional
                        excellence in Nigeria.
                    </p>

                    <p>
                        Best regards,<br>
                        <strong>Chartered Institute of Statisticians of
                        Nigeria (CISON)</strong>
                    </p>
                </div>

                <div style="background:#1A693D; color:#fff; text-align:center;
                            padding:15px; font-size:12px;">
                    Chartered Institute of Statisticians of Nigeria (CISON)
                </div>
            </div>
        </body>
        </html>
        """
