require "net/http"
require "json"
require "uri"

def validate_catalog(products)
  expected = %w[basic pro max].product(%w[monthly yearly]).to_h { |tier, period| ["com.premiumlivesub.#{tier}.#{period}", period == "monthly" ? "ONE_MONTH" : "ONE_YEAR"] }
  expected.each do |id, period|
    matches = products.select { |p| p["productId"] == id }
    raise "Missing, duplicate or incorrect period: #{id}" unless matches.size == 1 && matches.first["subscriptionPeriod"] == period
  end
  true
end

if __FILE__ == $PROGRAM_NAME
require "spaceship"
token = Spaceship::ConnectAPI::Token.create(key_id: ENV.fetch("ASC_KEY_ID"), issuer_id: ENV.fetch("ASC_ISSUER_ID"), key: ENV.fetch("ASC_KEY_BASE64"), is_key_content_base64: true, duration: 600)
def pages(path, token)
  rows = []
  while path
    uri = URI.join("https://api.appstoreconnect.apple.com", path)
    raise "Unexpected API origin" unless uri.scheme == "https" && uri.host == "api.appstoreconnect.apple.com" && uri.port == 443 && !uri.userinfo
    req = Net::HTTP::Get.new(uri)
    req["Authorization"] = "Bearer #{token.text}"
    response = Net::HTTP.start(uri.host, uri.port, use_ssl: true, open_timeout: 15, read_timeout: 30) { |http| http.request(req) }
    raise "Apple API HTTP #{response.code}" unless response.is_a?(Net::HTTPSuccess)
    body = JSON.parse(response.body)
    rows.concat(body.fetch("data"))
    path = body.fetch("links", {})["next"]
  end
  rows
end
apps = pages("/v1/apps?filter%5BbundleId%5D=com.premiumlivesub.app", token)
raise "Expected exactly one app" unless apps.size == 1 && apps.first.fetch("attributes").fetch("bundleId") == "com.premiumlivesub.app"
groups = pages("/v1/apps/#{apps.first.fetch('id')}/subscriptionGroups", token)
products = groups.flat_map { |g| pages("/v1/subscriptionGroups/#{g.fetch('id')}/subscriptions", token) }.map { |s| s.fetch("attributes").slice("productId", "subscriptionPeriod", "state") }
puts JSON.pretty_generate(products)
validate_catalog(products)
puts "Catalog IDs and periods verified; prices, review state and transactions require separate checks."

end
