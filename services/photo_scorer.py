def score_photos(photos):

    for photo in photos:

        photo.score = 0
        photo.reasons = []

        if photo.people_count >= 6:
            photo.score += 35
            photo.reasons.append("6人以上")

        elif photo.people_count >= 3:
            photo.score += 25
            photo.reasons.append("3～5人")

        elif photo.people_count >= 2:
            photo.score += 15
            photo.reasons.append("2人")

        else:
            photo.score -= 10
            photo.reasons.append("1人以下")

        if photo.blur_score >= 250:
            photo.score += 20
            photo.reasons.append("鮮明")

        elif photo.blur_score >= 150:
            photo.score += 10
            photo.reasons.append("やや鮮明")

        else:
            photo.score -= 20
            photo.reasons.append("ブレ気味")

        if photo.brightness >= 170:
            photo.score += 15
            photo.reasons.append("明るい")

        elif photo.brightness >= 120:
            photo.score += 5
            photo.reasons.append("適正な明るさ")

        else:
            photo.score -= 15
            photo.reasons.append("暗い")

        if photo.similarity >= 0.98:
            photo.score -= 15
            photo.reasons.append("類似写真")

        elif photo.similarity >= 0.95:
            photo.score -= 8
            photo.reasons.append("やや類似")