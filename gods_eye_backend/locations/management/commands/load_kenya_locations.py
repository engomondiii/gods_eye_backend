from django.core.management.base import BaseCommand
from gods_eye_backend.locations.models import Country, County, SubCounty, Ward


class Command(BaseCommand):
    help = 'Load Kenya location data (Country, Counties, Sub-Counties, Wards)'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Loading Kenya location data...'))
        
        # Create or get Kenya
        kenya, created = Country.objects.get_or_create(
            code='KE',
            defaults={'name': 'Kenya'}
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'✅ Created country: {kenya.name}'))
        else:
            self.stdout.write(self.style.WARNING(f'⚠️  Country already exists: {kenya.name}'))
        
        # Kenya's 47 counties with sample sub-counties
        counties_data = {
            'Mombasa': ['Changamwe', 'Jomvu', 'Kisauni', 'Likoni', 'Mvita', 'Nyali'],
            'Kwale': ['Kinango', 'Lunga Lunga', 'Matuga', 'Msambweni'],
            'Kilifi': ['Genze', 'Kaloleni', 'Kilifi North', 'Kilifi South', 'Magarini', 'Malindi', 'Rabai'],
            'Tana River': ['Bura', 'Galole', 'Garsen'],
            'Lamu': ['Lamu East', 'Lamu West'],
            'Taita Taveta': ['Mwatate', 'Taveta', 'Voi', 'Wundanyi'],
            'Garissa': ['Balambala', 'Dadaab', 'Fafi', 'Garissa Township', 'Ijara', 'Lagdera'],
            'Wajir': ['Eldas', 'Tarbaj', 'Wajir East', 'Wajir North', 'Wajir South', 'Wajir West'],
            'Mandera': ['Banissa', 'Lafey', 'Mandera East', 'Mandera North', 'Mandera South', 'Mandera West'],
            'Marsabit': ['Chalbi', 'Laisamis', 'Moyale', 'North Horr', 'Saku'],
            'Isiolo': ['Central', 'Garbatulla', 'Merti', 'North'],
            'Meru': ['Buuri', 'Igembe Central', 'Igembe North', 'Igembe South', 'Imenti Central', 'Imenti North', 'Imenti South', 'Tigania East', 'Tigania West'],
            'Tharaka Nithi': ['Chuka', 'Igambang\'ombe', 'Maara', 'Muthambi', 'Tharaka North', 'Tharaka South'],
            'Embu': ['Manyatta', 'Mbeere North', 'Mbeere South', 'Runyenjes'],
            'Kitui': ['Ikutha', 'Katulani', 'Kisasi', 'Kitui Central', 'Kitui East', 'Kitui South', 'Kitui West', 'Lower Yatta', 'Matinyani', 'Migwani', 'Mumoni', 'Mutitu', 'Mutomo', 'Muumoni', 'Mwingi Central', 'Mwingi North', 'Mwingi West', 'Nzambani', 'Tseikuru'],
            'Machakos': ['Athi River', 'Kangundo', 'Kathiani', 'Machakos Town', 'Masinga', 'Matungulu', 'Mavoko', 'Mwala', 'Yatta'],
            'Makueni': ['Kaiti', 'Kibwezi East', 'Kibwezi West', 'Kilome', 'Makueni', 'Mbooni'],
            'Nyandarua': ['Kinangop', 'Kipipiri', 'Ndaragwa', 'Ol Jorok', 'Ol Kalou'],
            'Nyeri': ['Kieni East', 'Kieni West', 'Mathira East', 'Mathira West', 'Mkurweni', 'Mukurweini', 'Nyeri Central', 'Nyeri South', 'Tetu'],
            'Kirinyaga': ['Gichugu', 'Kirinyaga Central', 'Kirinyaga East', 'Kirinyaga West', 'Mwea East', 'Mwea West', 'Ndia'],
            'Murang\'a': ['Gatanga', 'Kahuro', 'Kandara', 'Kangema', 'Kigumo', 'Kiharu', 'Mathioya', 'Murang\'a South'],
            'Kiambu': ['Gatundu North', 'Gatundu South', 'Githunguri', 'Juja', 'Kabete', 'Kiambaa', 'Kiambu', 'Kikuyu', 'Limuru', 'Ruiru', 'Thika Town'],
            'Turkana': ['Kibish', 'Loima', 'Turkana Central', 'Turkana East', 'Turkana North', 'Turkana South', 'Turkana West'],
            'West Pokot': ['Kapenguria', 'Kacheliba', 'Pokot South', 'Sigor'],
            'Samburu': ['Samburu Central', 'Samburu East', 'Samburu North'],
            'Trans Nzoia': ['Cherangany', 'Endebess', 'Kiminini', 'Kwanza', 'Saboti'],
            'Uasin Gishu': ['Ainabkoi', 'Kapseret', 'Kesses', 'Moiben', 'Soy', 'Turbo'],
            'Elgeyo Marakwet': ['Keiyo North', 'Keiyo South', 'Marakwet East', 'Marakwet West'],
            'Nandi': ['Aldai', 'Chesumei', 'Emgwen', 'Mosop', 'Nandi Hills', 'Tinderet'],
            'Baringo': ['Baringo Central', 'Baringo North', 'Baringo South', 'East Pokot', 'Mogotio', 'Tiaty'],
            'Laikipia': ['Laikipia Central', 'Laikipia East', 'Laikipia North', 'Laikipia West', 'Nyahururu'],
            'Nakuru': ['Bahati', 'Gilgil', 'Kuresoi North', 'Kuresoi South', 'Molo', 'Naivasha', 'Nakuru Town East', 'Nakuru Town West', 'Njoro', 'Rongai', 'Subukia'],
            'Narok': ['Narok East', 'Narok North', 'Narok South', 'Narok West', 'Transmara East', 'Transmara West'],
            'Kajiado': ['Kajiado Central', 'Kajiado East', 'Kajiado North', 'Kajiado South', 'Kajiado West'],
            'Kericho': ['Ainamoi', 'Belgut', 'Bureti', 'Kipkelion East', 'Kipkelion West', 'Soin Sigowet'],
            'Bomet': ['Bomet Central', 'Bomet East', 'Chepalungu', 'Konoin', 'Sotik'],
            'Kakamega': ['Butere', 'Ikolomani', 'Khwisero', 'Likuyani', 'Lugari', 'Lurambi', 'Matete', 'Matungu', 'Mumias East', 'Mumias West', 'Navakholo', 'Shinyalu'],
            'Vihiga': ['Emuhaya', 'Hamisi', 'Luanda', 'Sabatia', 'Vihiga'],
            'Bungoma': ['Bumula', 'Kabuchai', 'Kanduyi', 'Kimilili', 'Mt. Elgon', 'Sirisia', 'Tongaren', 'Webuye East', 'Webuye West'],
            'Busia': ['Budalangi', 'Butula', 'Funyula', 'Nambale', 'Teso North', 'Teso South'],
            'Siaya': ['Alego Usonga', 'Bondo', 'Gem', 'Rarieda', 'Ugenya', 'Ugunja'],
            'Kisumu': ['Kisumu Central', 'Kisumu East', 'Kisumu West', 'Muhoroni', 'Nyakach', 'Nyando', 'Seme'],
            'Homa Bay': ['Homa Bay Town', 'Kabondo Kasipul', 'Karachuonyo', 'Kasipul', 'Mbita', 'Ndhiwa', 'Rangwe', 'Suba North', 'Suba South'],
            'Migori': ['Awendo', 'Kuria East', 'Kuria West', 'Mabera', 'Ntimaru', 'Rongo', 'Suna East', 'Suna West', 'Uriri'],
            'Kisii': ['Bobasi', 'Bomachoge Borabu', 'Bomachoge Chache', 'Bonchari', 'Kitutu Chache North', 'Kitutu Chache South', 'Nyaribari Chache', 'Nyaribari Masaba', 'South Mugirango'],
            'Nyamira': ['Borabu', 'Kitutu Masaba', 'Manga', 'Masaba North', 'Nyamira North', 'Nyamira South'],
            'Nairobi': ['Dagoretti North', 'Dagoretti South', 'Embakasi Central', 'Embakasi East', 'Embakasi North', 'Embakasi South', 'Embakasi West', 'Kamukunji', 'Kasarani', 'Kibra', 'Langata', 'Makadara', 'Mathare', 'Roysambu', 'Ruaraka', 'Starehe', 'Westlands'],
        }
        
        county_count = 0
        subcounty_count = 0
        
        for county_name, subcounties in counties_data.items():
            # Create county
            county, created = County.objects.get_or_create(
                country=kenya,
                name=county_name,
                defaults={'code': county_name.lower().replace(' ', '_').replace('\'', '')}
            )
            
            if created:
                county_count += 1
                self.stdout.write(self.style.SUCCESS(f'  ✅ Created county: {county_name}'))
            
            # Create sub-counties
            for subcounty_name in subcounties:
                subcounty, created = SubCounty.objects.get_or_create(
                    county=county,
                    name=subcounty_name,
                    defaults={'code': f"{county.code}_{subcounty_name.lower().replace(' ', '_').replace('\'', '')}"}
                )
                
                if created:
                    subcounty_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'\n📊 Summary:'))
        self.stdout.write(self.style.SUCCESS(f'  Countries: {Country.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  Counties: {County.objects.count()} ({county_count} new)'))
        self.stdout.write(self.style.SUCCESS(f'  Sub-Counties: {SubCounty.objects.count()} ({subcounty_count} new)'))
        self.stdout.write(self.style.SUCCESS(f'\n✅ Kenya location data loaded successfully!'))