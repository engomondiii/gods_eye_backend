"""
Core constants used across the God's Eye backend
"""

# ==========================================
# USER ROLES
# ==========================================
class USER_ROLES:
    SUPER_ADMIN = 'super_admin'
    SCHOOL_ADMIN = 'school_admin'
    TEACHER = 'teacher'
    GUARDIAN = 'guardian'


# ==========================================
# GENDER CHOICES
# ==========================================
GENDER_CHOICES = [
    ('male', 'Male'),
    ('female', 'Female'),
    ('other', 'Other'),
]


# ==========================================
# RELATIONSHIP TYPES (Guardian to Student)
# ==========================================
RELATIONSHIP_CHOICES = [
    ('parent', 'Parent'),
    ('guardian', 'Guardian'),
    ('father', 'Father'),
    ('mother', 'Mother'),
    ('sibling', 'Sibling'),
    ('relative', 'Relative'),
    ('other', 'Other'),
]


# ==========================================
# KENYA CBC EDUCATION SYSTEM
# ==========================================
class EDUCATION_LEVELS:
    PRE_PRIMARY = 'pre_primary'
    PRIMARY = 'primary'
    JUNIOR_SECONDARY = 'junior_secondary'
    SENIOR_SECONDARY = 'senior_secondary'


EDUCATION_LEVEL_CHOICES = [
    (EDUCATION_LEVELS.PRE_PRIMARY, 'Pre-Primary'),
    (EDUCATION_LEVELS.PRIMARY, 'Primary'),
    (EDUCATION_LEVELS.JUNIOR_SECONDARY, 'Junior Secondary'),
    (EDUCATION_LEVELS.SENIOR_SECONDARY, 'Senior Secondary'),
]


# ==========================================
# GRADES (Kenya CBC System)
# ==========================================
class GRADES:
    PP1 = 'pp1'
    PP2 = 'pp2'
    GRADE_1 = 'grade_1'
    GRADE_2 = 'grade_2'
    GRADE_3 = 'grade_3'
    GRADE_4 = 'grade_4'
    GRADE_5 = 'grade_5'
    GRADE_6 = 'grade_6'
    GRADE_7 = 'grade_7'
    GRADE_8 = 'grade_8'
    GRADE_9 = 'grade_9'
    FORM_1 = 'form_1'
    FORM_2 = 'form_2'
    FORM_3 = 'form_3'
    FORM_4 = 'form_4'


GRADE_CHOICES = [
    (GRADES.PP1, 'PP1'),
    (GRADES.PP2, 'PP2'),
    (GRADES.GRADE_1, 'Grade 1'),
    (GRADES.GRADE_2, 'Grade 2'),
    (GRADES.GRADE_3, 'Grade 3'),
    (GRADES.GRADE_4, 'Grade 4'),
    (GRADES.GRADE_5, 'Grade 5'),
    (GRADES.GRADE_6, 'Grade 6'),
    (GRADES.GRADE_7, 'Grade 7'),
    (GRADES.GRADE_8, 'Grade 8'),
    (GRADES.GRADE_9, 'Grade 9'),
    (GRADES.FORM_1, 'Form 1'),
    (GRADES.FORM_2, 'Form 2'),
    (GRADES.FORM_3, 'Form 3'),
    (GRADES.FORM_4, 'Form 4'),
]


# ==========================================
# ACADEMIC TERMS
# ==========================================
class TERMS:
    TERM_1 = 'term_1'
    TERM_2 = 'term_2'
    TERM_3 = 'term_3'


TERM_CHOICES = [
    (TERMS.TERM_1, 'Term 1'),
    (TERMS.TERM_2, 'Term 2'),
    (TERMS.TERM_3, 'Term 3'),
]


# ==========================================
# ATTENDANCE METHODS
# ==========================================
class ATTENDANCE_METHODS:
    QR_CODE = 'qr_code'
    FINGERPRINT = 'fingerprint'
    FACE_RECOGNITION = 'face_recognition'
    ONE_TIME_CODE = 'otc'
    MANUAL = 'manual'


ATTENDANCE_METHOD_CHOICES = [
    (ATTENDANCE_METHODS.QR_CODE, 'QR Code'),
    (ATTENDANCE_METHODS.FINGERPRINT, 'Fingerprint'),
    (ATTENDANCE_METHODS.FACE_RECOGNITION, 'Face Recognition'),
    (ATTENDANCE_METHODS.ONE_TIME_CODE, 'One-Time Code'),
    (ATTENDANCE_METHODS.MANUAL, 'Manual'),
]


# ==========================================
# ATTENDANCE TYPES
# ==========================================
class ATTENDANCE_TYPES:
    CHECK_IN = 'check_in'
    CHECK_OUT = 'check_out'


ATTENDANCE_TYPE_CHOICES = [
    (ATTENDANCE_TYPES.CHECK_IN, 'Check In'),
    (ATTENDANCE_TYPES.CHECK_OUT, 'Check Out'),
]


# ==========================================
# ATTENDANCE STATUS
# ==========================================
class ATTENDANCE_STATUS:
    PRESENT = 'present'
    ABSENT = 'absent'
    LATE = 'late'
    EXCUSED = 'excused'
    UNKNOWN = 'unknown'


ATTENDANCE_STATUS_CHOICES = [
    (ATTENDANCE_STATUS.PRESENT, 'Present'),
    (ATTENDANCE_STATUS.ABSENT, 'Absent'),
    (ATTENDANCE_STATUS.LATE, 'Late'),
    (ATTENDANCE_STATUS.EXCUSED, 'Excused'),
    (ATTENDANCE_STATUS.UNKNOWN, 'Unknown'),
]


# ==========================================
# PAYMENT STATUS
# ==========================================
class PAYMENT_STATUS:
    PENDING = 'pending'
    APPROVED = 'approved'
    PAID = 'paid'
    PARTIALLY_PAID = 'partially_paid'
    REJECTED = 'rejected'
    CANCELLED = 'cancelled'
    OVERDUE = 'overdue'


PAYMENT_STATUS_CHOICES = [
    (PAYMENT_STATUS.PENDING, 'Pending'),
    (PAYMENT_STATUS.APPROVED, 'Approved'),
    (PAYMENT_STATUS.PAID, 'Paid'),
    (PAYMENT_STATUS.PARTIALLY_PAID, 'Partially Paid'),
    (PAYMENT_STATUS.REJECTED, 'Rejected'),
    (PAYMENT_STATUS.CANCELLED, 'Cancelled'),
    (PAYMENT_STATUS.OVERDUE, 'Overdue'),
]


# ==========================================
# PAYMENT FLEXIBILITY
# ==========================================
class PAYMENT_FLEXIBILITY:
    FULL_ONLY = 'full_only'
    FLEXIBLE = 'flexible'
    INSTALLMENT_PLAN = 'installment_plan'


PAYMENT_FLEXIBILITY_CHOICES = [
    (PAYMENT_FLEXIBILITY.FULL_ONLY, 'Full Payment Only'),
    (PAYMENT_FLEXIBILITY.FLEXIBLE, 'Flexible'),
    (PAYMENT_FLEXIBILITY.INSTALLMENT_PLAN, 'Installment Plan'),
]


# ==========================================
# NOTIFICATION TYPES
# ==========================================
class NOTIFICATION_TYPES:
    ATTENDANCE = 'attendance'
    PAYMENT = 'payment'
    GENERAL = 'general'
    EMERGENCY = 'emergency'
    ACADEMIC = 'academic'


NOTIFICATION_TYPE_CHOICES = [
    (NOTIFICATION_TYPES.ATTENDANCE, 'Attendance'),
    (NOTIFICATION_TYPES.PAYMENT, 'Payment'),
    (NOTIFICATION_TYPES.GENERAL, 'General'),
    (NOTIFICATION_TYPES.EMERGENCY, 'Emergency'),
    (NOTIFICATION_TYPES.ACADEMIC, 'Academic'),
]


# ==========================================
# NOTIFICATION CHANNELS
# ==========================================
class NOTIFICATION_CHANNELS:
    EMAIL = 'email'
    SMS = 'sms'
    PUSH = 'push'
    IN_APP = 'in_app'


NOTIFICATION_CHANNEL_CHOICES = [
    (NOTIFICATION_CHANNELS.EMAIL, 'Email'),
    (NOTIFICATION_CHANNELS.SMS, 'SMS'),
    (NOTIFICATION_CHANNELS.PUSH, 'Push Notification'),
    (NOTIFICATION_CHANNELS.IN_APP, 'In-App'),
]


# ==========================================
# M-PESA TRANSACTION STATUS
# ==========================================
class MPESA_STATUS:
    PENDING = 'pending'
    COMPLETED = 'completed'
    FAILED = 'failed'
    CANCELLED = 'cancelled'


MPESA_STATUS_CHOICES = [
    (MPESA_STATUS.PENDING, 'Pending'),
    (MPESA_STATUS.COMPLETED, 'Completed'),
    (MPESA_STATUS.FAILED, 'Failed'),
    (MPESA_STATUS.CANCELLED, 'Cancelled'),
]


# ==========================================
# KENYA COUNTIES (47 Counties)
# ==========================================
KENYA_COUNTIES = [
    ('mombasa', 'Mombasa'),
    ('kwale', 'Kwale'),
    ('kilifi', 'Kilifi'),
    ('tana_river', 'Tana River'),
    ('lamu', 'Lamu'),
    ('taita_taveta', 'Taita Taveta'),
    ('garissa', 'Garissa'),
    ('wajir', 'Wajir'),
    ('mandera', 'Mandera'),
    ('marsabit', 'Marsabit'),
    ('isiolo', 'Isiolo'),
    ('meru', 'Meru'),
    ('tharaka_nithi', 'Tharaka Nithi'),
    ('embu', 'Embu'),
    ('kitui', 'Kitui'),
    ('machakos', 'Machakos'),
    ('makueni', 'Makueni'),
    ('nyandarua', 'Nyandarua'),
    ('nyeri', 'Nyeri'),
    ('kirinyaga', 'Kirinyaga'),
    ('muranga', 'Murang\'a'),
    ('kiambu', 'Kiambu'),
    ('turkana', 'Turkana'),
    ('west_pokot', 'West Pokot'),
    ('samburu', 'Samburu'),
    ('trans_nzoia', 'Trans Nzoia'),
    ('uasin_gishu', 'Uasin Gishu'),
    ('elgeyo_marakwet', 'Elgeyo Marakwet'),
    ('nandi', 'Nandi'),
    ('baringo', 'Baringo'),
    ('laikipia', 'Laikipia'),
    ('nakuru', 'Nakuru'),
    ('narok', 'Narok'),
    ('kajiado', 'Kajiado'),
    ('kericho', 'Kericho'),
    ('bomet', 'Bomet'),
    ('kakamega', 'Kakamega'),
    ('vihiga', 'Vihiga'),
    ('bungoma', 'Bungoma'),
    ('busia', 'Busia'),
    ('siaya', 'Siaya'),
    ('kisumu', 'Kisumu'),
    ('homa_bay', 'Homa Bay'),
    ('migori', 'Migori'),
    ('kisii', 'Kisii'),
    ('nyamira', 'Nyamira'),
    ('nairobi', 'Nairobi'),
]


# ==========================================
# SCHOOL TYPES
# ==========================================
class SCHOOL_TYPES:
    PUBLIC = 'public'
    PRIVATE = 'private'
    INTERNATIONAL = 'international'


SCHOOL_TYPE_CHOICES = [
    (SCHOOL_TYPES.PUBLIC, 'Public'),
    (SCHOOL_TYPES.PRIVATE, 'Private'),
    (SCHOOL_TYPES.INTERNATIONAL, 'International'),
]


# ==========================================
# SCHOOL LEVELS
# ==========================================
class SCHOOL_LEVELS:
    PRE_PRIMARY = 'pre_primary'
    PRIMARY = 'primary'
    SECONDARY = 'secondary'
    MIXED = 'mixed'


SCHOOL_LEVEL_CHOICES = [
    (SCHOOL_LEVELS.PRE_PRIMARY, 'Pre-Primary Only'),
    (SCHOOL_LEVELS.PRIMARY, 'Primary Only'),
    (SCHOOL_LEVELS.SECONDARY, 'Secondary Only'),
    (SCHOOL_LEVELS.MIXED, 'Mixed (Primary & Secondary)'),
]


# ==========================================
# APPROVAL STATUS
# ==========================================
class APPROVAL_STATUS:
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'


APPROVAL_STATUS_CHOICES = [
    (APPROVAL_STATUS.PENDING, 'Pending'),
    (APPROVAL_STATUS.APPROVED, 'Approved'),
    (APPROVAL_STATUS.REJECTED, 'Rejected'),
]