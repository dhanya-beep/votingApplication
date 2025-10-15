from marshmallow import Schema, fields, validate


class VoteSchema(Schema):
    voter_id = fields.Str(required=True, validate=validate.Length(min=3, max=256))
    candidate_id = fields.Int(required=True, validate=validate.Range(min=1))
    

